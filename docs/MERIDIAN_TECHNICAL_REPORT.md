# Building Meridian: A Deep Dive into a Polyglot Geospatial Intelligence Engine

**Authors:** Sia Simran A (PES1UG24CS453) & Simret M Kotian (PES1UG24CS456)  
**Project:** Meridian Geospatial Intelligence Platform  
**Architecture:** PostgreSQL + PostGIS · pgvector · MongoDB · Supabase · Next.js 16 · React 19  
**Aesthetic:** Clean Monochrome / Architectural Report  

---

> *"Most database tutorials give you a neat, artificial dichotomy: you either use a strict relational database for enterprise consistency, or you abandon structure for a flexible document store. In real-world engineering, you almost always need both."*

---

## 1. The Engineering Dilemma: Why One Database Is Never Enough

When building location-aware software, developers frequently hit an architectural brick wall. On one side of the platform, you have entities that demand unyielding relational rigor: user accounts, password hashes, verified points of interest (POIs), weekly operating hours, ratings, and role-based permissions. If a restaurant's opening schedule becomes corrupt or a check-in references a deleted user, the relational integrity of your system collapses.

On the other side of the platform, you have raw movement telemetry: continuous streams of GPS coordinates broadcast from mobile devices or IoT vehicle trackers. These readings arrive in rapid bursts, containing timestamps, coordinates, instantaneous speed, heading, altitude, and volatile hardware states like battery levels.

```
+---------------------------------------------------------------------------------------+
|                                    MERIDIAN PLATFORM                                  |
+-------------------------------------------+-------------------------------------------+
|         RELATIONAL DOMAIN                 |            STREAMING TELEMETRY            |
|   (PostgreSQL 16 + PostGIS + pgvector)    |                 (MongoDB 8)               |
+-------------------------------------------+-------------------------------------------+
| - Strict 3NF relational schema            | - High-throughput document ingestion      |
| - Referential integrity & foreign keys    | - Embedded time-series GPS point arrays   |
| - Spheroidal geodesic queries (ST_DWithin)| - Dynamic sensor payloads & battery stats |
| - High-dimensional vector embeddings      | - Map-reduce & multi-stage aggregations   |
+-------------------------------------------+-------------------------------------------+
                     \                                     /
                      \                                   /
                       v                                 v
          +------------------------------------------------------------+
          |             NEXT.JS 16 APP ROUTER RUNTIME                  |
          |       Polyglot Route Handlers & Server Components          |
          +------------------------------------------------------------+
                                       |
                                       v
          +------------------------------------------------------------+
          |           DYNAMIC REACT 19 + LEAFLET INTERFACE             |
          |       Vector Search · Spatial Radii · Trajectory Maps      |
          +------------------------------------------------------------+
```

Attempting to wedge both domains into a single database engine produces painful trade-offs:
1. **Forcing GPS telemetry into relational tables** requires either creating millions of row records for individual coordinates—triggering write contention, index thrashing, and high table-lock latency—or storing them as unindexed serialized text.
2. **Forcing business entities into a document store** compromises normalization, leading to orphan records, duplicated opening hours, and nightmare multi-document rollback handling without declarative foreign keys.

Meridian resolves this dilemma through a **polyglot persistence architecture**. We let PostgreSQL (supercharged with PostGIS and pgvector, hosted on Supabase) manage our relational and geospatial truth, while MongoDB absorbs the high-frequency GPS streams. Tying them together is Next.js 16's App Router, serving as the real-time orchestrator.

Here is the blueprint of how it all works under the hood.

---

## 2. Conceptual Architecture: The Chen ER Model

Before writing a single migration or collection schema, we modeled our problem space conceptually using Chen's Entity-Relationship notation. 

The diagram below maps every core entity set, weak entity, multivalued property, relationship cardinality, and the critical polyglot bridge between SQL and NoSQL.

![Meridian Conceptual ER Diagram (Chen Notation)](./diagrams/chen_er_diagram.png)

### Deconstructing the Conceptual Relationships

1. **User and Identity Domain:**
   - `User` is our central security entity, identified by `user_id`, with attributes `email`, `display_name`, and `role`.
   - A `User` initiates two primary activities: creating places (`User` — *Creates* [1:N] — `Place`) and logging their physical presence (`User` — *Logs* [1:N] — `CheckIn`).
   - A `User` can author multiple reviews (`User` — *Writes* [1:N] — `Review`).

2. **Place Intelligence & Spatial Taxonomy:**
   - `Place` represents physical establishments, anchored by `location (Pt)` (a geographic coordinate point). Its derived attribute `avg_rating` represents an aggregated metric computed from published reviews.
   - Places do not exist in isolation; they are classified into a category taxonomy (`Place` — *ClassifiedIn* [M:N] — `Category`). A venue like a café-bookstore belongs to multiple categories simultaneously.
   - Operating schedules represent a classic 1:N relationship (`Place` — *HasSchedule* [1:N] — `PlaceWeeklyHours`). Because hours depend entirely on the place's existence, each schedule row is keyed to the parent venue.

3. **Reviews, Ratings, and Vector Intelligence:**
   - A `Place` receives reviews (`Place` — *Receives* [1:N] — `Review`), capturing structured scalar ratings (`1` to `5`) and qualitative text bodies.
   - Text alone is difficult to query semantically. We introduced `ReviewEmbedding` as a 1:1 weak entity (`Review` — *HasVector* [1:1] — `ReviewEmbedding`). It stores a 384-dimensional dense vector representing the contextual semantic meaning of the review text, enabling cosine-distance similarity searches.

4. **The Polyglot Boundary Reference:**
   - Notice the dashed relationship line: `CheckIn` — *Generates* [1:N] — `GPSTrace (NoSQL)`.
   - While a check-in is an atomic relational event (user $U$ checked into place $P$ at timestamp $T$), the actual path taken to get there is a rich trajectory containing dozens or hundreds of GPS telemetry samples. Rather than bloating PostgreSQL with coordinates, the system stores the continuous path in MongoDB under `GPSTrace`, linked loosely across the boundary by the `userId`.

---

## 3. Relational Precision: The 3NF Schema & PostgreSQL Foundation

While Chen notation gives us the conceptual map, relational databases require mathematical rigor. We transformed our conceptual entities into a physical relational schema strictly normalized to **Third Normal Form (3NF)**.

![Meridian Relational Schema 3NF](./diagrams/relational_schema_3nf.png)

### The Mathematics of 3NF Normalization

A relation is in 3NF if and only if it is in 2NF and every non-prime attribute is non-transitively dependent on every candidate key. Put simply in database parlance: **every attribute must depend on the key, the whole key, and nothing but the key.**

```
   Functional Dependency (FD):   X  ---------->  Y
                                (PK)           (Non-Key)

   3NF Rule: For every non-trivial FD X -> Y:
             - Either X is a superkey, OR
             - Y is a prime attribute (part of a candidate key).
```

In the diagram above:
- **Red Arrows** represent verified **Functional Dependencies (FDs)** originating from candidate keys to non-prime attributes.
- **Solid Black Arrows** represent **Referential Integrity Constraints (Foreign Keys)**.
- **Dashed Blue Arrow** marks the polyglot foreign reference connecting MongoDB `userId` back to PostgreSQL `users.user_id`.

#### How Meridian Eliminates Anomalies:

| Table | Candidate Key | Non-Prime Attributes | Why It Satisfies 3NF |
|---|---|---|---|
| `users` | `user_id` | `email`, `display_name`, `password_hash`, `role`, `is_active` | All attributes are determined exclusively by `user_id`. No transitive dependencies exist. |
| `auth_sessions` | `session_id` | `user_id`, `expires_at`, `revoked_at` | Fully determined by `session_id`. Expired sessions can be revoked or purged without altering user credentials. |
| `places` | `place_id` | `name`, `description`, `location`, `time_zone`, `created_by_user` | Operating hours and category assignments are deliberately decoupled into child tables, preventing multivalued and transitive dependencies. |
| `place_categories` | `(place_id, category_id)` | *None (All-key relation)* | Eliminates insertion/deletion anomalies in many-to-many associations. Deleting a category does not delete the place. |
| `place_weekly_hours`| `(place_id, iso_weekday, period_no)` | `is_closed`, `opens_at`, `closes_at` | The composite primary key represents place, day of week, and split-shift interval. Zero partial dependencies exist (satisfies 2NF and 3NF). |
| `reviews` | `review_id` | `place_id`, `author_user_id`, `rating`, `body`, `status` | Reviewer identity and destination venue are direct foreign keys. Aggregated place ratings are calculated dynamically via SQL views rather than stored as non-normal columns. |
| `review_embeddings`| `review_id` | `embedding (v384)`, `model_name`, `model_revision` | Isolates high-overhead vector data from the transactional `reviews` table, preserving relational query performance. |

---

## 4. Deep-Dive: PostgreSQL, PostGIS, and Vector Intelligence

### 4.1 True Geodesic Queries with PostGIS

A rookie mistake in geospatial engineering is storing coordinates as two separate `float` columns (`latitude`, `longitude`) and querying them using the Pythagorean theorem or basic bounding boxes. 

Earth is not flat; it is an oblate spheroid. A degree of longitude at the equator spans approximately 111.32 kilometers, but shrinks to near zero at the poles. In planar geometry (`geometry`), calculations skew severely over real geographic distances.

Meridian leverages PostGIS's native `geography(Point, 4326)` data type:

```sql
CREATE TABLE IF NOT EXISTS places (
    place_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL,
    description text,
    location geography(Point, 4326) NOT NULL,
    time_zone text NOT NULL,
    ...
);
```

#### Why EPSG:4326?
`4326` designates the World Geodetic System 1984 (WGS 84)—the standard coordinate frame used by GPS satellites worldwide. When using `geography(Point, 4326)`, PostGIS automatically executes distance calculations on the spheroid using Great-Circle and Vincenty algorithms, returning distances directly in meters.

#### Spatial Indexing with GiST (Generalized Search Tree)
Standard B-Trees can only index one-dimensional, linearly sortable data. Coordinates, however, are inherently multi-dimensional. Meridian enforces a **GiST (Generalized Search Tree) index** using an R-Tree hierarchy:

```sql
CREATE INDEX IF NOT EXISTS places_location_gist_idx ON places USING gist (location);
```

The GiST index organizes coordinates into minimum bounding rectangles (MBRs). When querying for places within 5 kilometers of a user, the database traverses bounding boxes hierarchically, discarding millions of irrelevant coordinates in logarithmic $O(\log N)$ time rather than performing a catastrophic full-table scan.

#### The High-Performance Nearby Places Query
Here is the production SQL function powering our nearby spatial search:

```sql
SELECT 
    p.place_id,
    p.name,
    p.description,
    ST_Y(p.location::geometry) AS latitude,
    ST_X(p.location::geometry) AS longitude,
    ROUND(ST_Distance(p.location, ST_SetSRID(ST_MakePoint($1, $2), 4326)::geography)::numeric, 1) AS distance_meters,
    COALESCE(rs.avg_rating, 0) AS avg_rating,
    COALESCE(rs.review_count, 0) AS review_count
FROM places p
LEFT JOIN published_place_rating_summary rs ON rs.place_id = p.place_id
WHERE p.is_active = true
  AND ST_DWithin(p.location, ST_SetSRID(ST_MakePoint($1, $2), 4326)::geography, $3)
ORDER BY distance_meters ASC
LIMIT $4 OFFSET $5;
```

Notice the use of `ST_DWithin`. Unlike calculating `ST_Distance(...) < radius` in the `WHERE` clause (which can bypass index traversal in unoptimized query plans), `ST_DWithin` is explicitly recognized by the PostGIS query planner, directly utilizing the GiST bounding-box index before running fine-grained distance calculations.

### 4.2 Semantic Review Intelligence with pgvector

Keywords fail when users search for concepts rather than exact tokens. A search for *"cozy café with good workspace"* will miss reviews that say *"quiet atmosphere, reliable Wi-Fi, and plush seating."*

To bridge this semantic gap, Meridian uses **pgvector**:
```sql
CREATE TABLE IF NOT EXISTS review_embeddings (
    review_id uuid PRIMARY KEY REFERENCES reviews(review_id) ON DELETE CASCADE,
    embedding vector(384) NOT NULL,
    model_name text NOT NULL,
    model_revision text,
    created_at timestamptz NOT NULL DEFAULT now()
);
```

By storing 384-dimensional dense vectors generated by lightweight embedding models (e.g., `all-MiniLM-L6-v2`), we can perform cosine-similarity searches (`<=>` operator) directly inside PostgreSQL:
```sql
SELECT r.place_id, r.body, 1 - (re.embedding <=> $1) AS similarity
FROM reviews r
JOIN review_embeddings re ON re.review_id = r.review_id
ORDER BY re.embedding <=> $1
LIMIT 5;
```

This co-locates relational ACID operations with AI-native semantic search in the same database engine.

---

## 5. MongoDB & Telemetry Engine: Ingesting the Moving World

If PostgreSQL is the structured foundation of Meridian, MongoDB is its high-velocity pulse.

### 5.1 The Telemetry Document Model

GPS trackers do not emit clean relational rows; they emit continuous streams of time-series telemetry. A delivery driver navigating Bengaluru's streets produces hundreds of readings per hour. Storing each coordinate as an isolated relational row leads to database bloat and inefficient joins.

In MongoDB, we model an entire journey as a single, coherent document in the `gps_traces` collection:

```json
{
  "_id": { "$oid": "673f1a2b9c8d7e6f5a4b3c2d" },
  "userId": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
  "deviceId": "bengaluru-delivery-scooter-14",
  "batteryLevel": 82,
  "points": [
    {
      "latitude": 12.971598,
      "longitude": 77.594562,
      "timestamp": "2026-11-20T10:00:00.000Z",
      "speed": 11.2,
      "altitude": 920.4,
      "heading": 182.5,
      "accuracy": 3.8
    },
    {
      "latitude": 12.972105,
      "longitude": 77.595120,
      "timestamp": "2026-11-20T10:00:15.000Z",
      "speed": 14.8,
      "altitude": 921.1,
      "heading": 180.0,
      "accuracy": 4.1
    }
  ],
  "metadata": {
    "vehicle": "Electric Two-Wheeler",
    "routeTag": "MG-Road-to-Indiranagar"
  },
  "createdAt": "2026-11-20T10:00:00.000Z",
  "updatedAt": "2026-11-20T10:25:30.000Z"
}
```

### 5.2 Enforcing Integrity at the BSON Layer: `$jsonSchema`

One common criticism of NoSQL is the risk of "garbage in, garbage out." Without a schema, bad clients can inject corrupted payloads.

Meridian eliminates this vulnerability by enforcing engine-level validation rules directly on MongoDB using `$jsonSchema`. Any insert or update violating the schema is rejected by the database engine:

```javascript
await db.command({
  collMod: "gps_traces",
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["userId", "deviceId", "points", "createdAt"],
      properties: {
        userId: { bsonType: "string", description: "Must match PostgreSQL user_id" },
        deviceId: { bsonType: "string", minLength: 1 },
        batteryLevel: { bsonType: ["int", "double", "null"], minimum: 0, maximum: 100 },
        points: {
          bsonType: "array",
          minItems: 1,
          items: {
            bsonType: "object",
            required: ["latitude", "longitude", "timestamp"],
            properties: {
              latitude: { bsonType: ["double", "int"], minimum: -90, maximum: 90 },
              longitude: { bsonType: ["double", "int"], minimum: -180, maximum: 180 },
              timestamp: { bsonType: "date" },
              speed: { bsonType: ["double", "int", "null"], minimum: 0 }
            }
          }
        }
      }
    }
  }
});
```

### 5.3 Aggregation Pipelines: Extracting Intelligence from Chaos

Telemetry is useless without aggregation. Rather than pulling thousands of raw GPS points into server memory, Meridian pushes the computation down to MongoDB's aggregation engine.

#### Daily Platform Activity Aggregation
To render our daily movement charts, the server runs a multi-stage aggregation pipeline:

```javascript
const dailyTrends = await collection.aggregate([
  { $match: { createdAt: { $gte: thirtyDaysAgo } } },
  {
    $project: {
      day: { $dateToString: { format: "%Y-%m-%d", date: "$createdAt" } },
      pointCount: { $size: "$points" },
      avgSpeed: { $avg: "$points.speed" },
      userId: 1,
      deviceId: 1
    }
  },
  {
    $group: {
      _id: "$day",
      totalTraces: { $sum: 1 },
      totalPoints: { $sum: "$pointCount" },
      activeUsers: { $addToSet: "$userId" },
      activeDevices: { $addToSet: "$deviceId" },
      averageSpeed: { $avg: "$avgSpeed" }
    }
  },
  {
    $project: {
      date: "$_id",
      totalTraces: 1,
      totalPoints: 1,
      uniqueUsersCount: { $size: "$activeUsers" },
      uniqueDevicesCount: { $size: "$activeDevices" },
      averageSpeed: { $round: ["$averageSpeed", 2] }
    }
  },
  { $sort: { date: 1 } }
]).toArray();
```

This single query transforms raw trajectory blobs into compact, chart-ready time-series metrics without transferring megabytes of raw coordinates over the wire.

### 5.4 High-Precision Haversine Trajectory Calculation

To calculate total travel distance across GPS coordinates in application code, Meridian uses the spherical law of haversines:

$$\Delta\sigma = 2 \arcsin \left( \sqrt{ \sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta\lambda}{2}\right) } \right)$$

$$d = R \cdot \Delta\sigma$$

Where $R = 6,371,000\text{ meters}$ (Earth's mean radius), $\phi$ represents latitude in radians, and $\lambda$ represents longitude. Our TypeScript implementation (`src/lib/analytics/haversine.ts`) iterates sequentially through each point pair, rejecting duplicate timestamps and computing segment distance, duration, and instantaneous velocity.

---

## 6. The Dynamic Glue: Next.js 16 & Supabase

A polyglot database architecture sounds elegant in theory, but in practice it presents two formidable challenges:
1. **How do you keep cloud PostgreSQL infrastructure flexible, performant, and dynamically scalable without manual database DevOps?**
2. **How does the frontend seamlessly consume data that lives across two completely different database paradigms?**

This is where **Supabase** and **Next.js 16** come together.

### 6.1 Supabase: Making Relational Cloud Infrastructure Dynamic

In traditional setups, configuring PostgreSQL with PostGIS, pgvector, and connection pooling requires spinning up dedicated virtual machines, compiling C extensions, tuning memory buffers, and managing failovers.

Supabase simplifies this dramatically:
- **Instant Extension Provisioning:** PostGIS and pgvector activate with a single DDL command (`CREATE EXTENSION IF NOT EXISTS postgis;`).
- **Connection Pooling with Supavisor:** Next.js uses serverless and edge Route Handlers. Each serverless invocation could easily open a new connection to PostgreSQL, quickly exhausting PostgreSQL's `max_connections` limit. Supabase provides transaction-mode connection pooling (via Supavisor/PgBouncer) on port `6543`, multiplexing hundreds of incoming Next.js requests into a lean, persistent set of physical database connections.
- **SSL-Encrypted Client Management:** Our database connection pool in `src/lib/db.ts` dynamically detects whether the app is running against a local container or a cloud Supabase instance, automatically applying SSL certificates and connection timeout policies:

```typescript
function getPool(): Pool {
  if (!process.env.DATABASE_URL) {
    throw new Error("DATABASE_URL is not configured for the server");
  }

  if (!globalWithPool.geointelPool) {
    const isLocal =
      process.env.DATABASE_URL.includes("127.0.0.1") ||
      process.env.DATABASE_URL.includes("localhost");

    globalWithPool.geointelPool = new Pool({
      connectionString: process.env.DATABASE_URL,
      ssl: isLocal ? undefined : { rejectUnauthorized: false },
      max: 10,
      idleTimeoutMillis: 30_000,
      connectionTimeoutMillis: 10_000,
      application_name: "geointel-web",
    });
  }

  return globalWithPool.geointelPool;
}
```

With one script (`database/supabase_setup.sql`), the entire 3NF schema, spatial extensions, triggers, views, and seed data are provisioned onto Supabase in seconds.

### 6.2 Next.js 16 (App Router): The Polyglot Orchestrator

Next.js 16 does not just serve HTML; its App Router architecture acts as the unified middleware layer that seamlessly bridges PostgreSQL and MongoDB.

```
       CLIENT BROWSER (React 19)
                   |
       GET /api/traces/:id
                   |
                   v
    NEXT.JS 16 API ROUTE HANDLER
         (Polyglot Orchestration)
         /                      \
   1. Query MongoDB        2. Query PostgreSQL
      for GPS Points          for User & Place Details
         \                      /
          v                    v
    UNIFIED COMPOSITE RESPONSE
                   |
                   v
       INTERACTIVE MAP & CHARTS
```

#### Why Server-Side Route Handlers Matter
By performing polyglot data stitching on the server side:
1. **Zero Database Credential Leakage:** Neither PostgreSQL passwords nor MongoDB URIs ever reach the client browser.
2. **Unified Data Contracts:** The frontend never needs to know which database holds which field. A call to `/api/traces/[id]` queries MongoDB for the coordinate trajectory, queries PostgreSQL for the author's display name and any associated place check-ins, calculates Haversine metrics, and returns a single, cohesive JSON payload.
3. **Type-Safe Validation with Zod:** Every incoming trace and spatial filter is validated at runtime before it touches either database engine.

### 6.3 Dynamic Interactive UI: React 19, Leaflet, and Recharts

On the frontend, Meridian translates complex spatial data into an intuitive visual experience:
- **Leaflet & React Leaflet:** Render vector polylines of recorded GPS routes on OpenStreetMap tile layers, calculating dynamic bounding boxes so the map automatically pans and zooms to frame any selected journey.
- **Recharts:** Dynamically visualize trajectory velocity curves, elevation changes over time, and weekly platform telemetry aggregates.
- **Concurrent React 19 Transitions:** Keep map interactions responsive and buttery smooth even when streaming large telemetry files.

---

## 7. Architectural Reflections & Takeaways

Building Meridian reinforced several key architectural lessons:

1. **Polyglot Persistence is a Superpower When Boundaries Are Clear:** Dividing relational integrity (PostgreSQL/Supabase) from streaming trajectory documents (MongoDB) eliminated compromise. Each database operates exactly where its performance and data model excel.
2. **Normalize in Relational, Aggregate in Document:** Sticking to 3NF in PostgreSQL guarantees that our business logic remains spotless and bug-free. In MongoDB, leveraging rich embedded documents and aggregation pipelines ensures that telemetry analysis remains blazing fast.
3. **Modern Cloud Tooling Removes Traditional Friction:** Pairing Supabase's managed Postgres capabilities with Next.js 16's serverless orchestration proves that modern engineering teams can build sophisticated, enterprise-grade geospatial architectures without an army of DevOps engineers.

Meridian stands as proof that when you select the right database tools for the right data paradigms, you don't just build a functional system—you build an architecture that scales cleanly and gracefully.

---

### Project Credits & Academic Details
- **Institution:** Department of Computer Science & Engineering, PES University
- **Course:** Database Management Systems (DBMS Level 3 Capstone)
- **Engineers:** 
  - **Sia Simran A** (SRN: `PES1UG24CS453`)
  - **Simret M Kotian** (SRN: `PES1UG24CS456`)
- **Interactive Schema Viewer:** [`docs/diagrams/index.html`](./diagrams/index.html)
- **Repository:** [Meridian Geospatial Intelligence Platform](https://github.com/siasimran-magic/Meridian-Geospatial-Intelligence-Platform)
