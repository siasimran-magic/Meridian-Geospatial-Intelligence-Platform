import os
import subprocess
import base64

def generate_pdf():
    base_dir = r"C:\Users\siasi\Downloads\dbmsproj\Meridian-Geospatial-Intelligence-Platform"
    docs_dir = os.path.join(base_dir, "docs")
    diagrams_dir = os.path.join(docs_dir, "diagrams")
    
    chen_path = os.path.join(diagrams_dir, "chen_er_diagram.png")
    schema_path = os.path.join(diagrams_dir, "relational_schema_3nf.png")
    
    with open(chen_path, "rb") as f:
        chen_b64 = "data:image/png;base64," + base64.b64encode(f.read()).decode("utf-8")
        
    with open(schema_path, "rb") as f:
        schema_b64 = "data:image/png;base64," + base64.b64encode(f.read()).decode("utf-8")
        
    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Meridian: Polyglot Geospatial Intelligence Engine Report</title>
  <style>
    @page {{
      size: A4;
      margin: 18mm 16mm 18mm 16mm;
      @bottom-right {{
        content: counter(page);
      }}
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      background: #ffffff;
      color: #111111;
      font-family: "Charter", "Bitstream Charter", "Sitka Text", "Cambria", Georgia, serif;
      font-size: 15px;
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }}

    .report-container {{
      max-width: 100%;
      margin: 0 auto;
    }}

    header {{
      border-bottom: 2.5px solid #000000;
      padding-bottom: 18px;
      margin-bottom: 24px;
    }}

    .badge {{
      display: inline-block;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 10px;
      font-weight: 800;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      background: #000000;
      color: #ffffff;
      padding: 3px 8px;
      border-radius: 2px;
      margin-bottom: 10px;
    }}

    h1 {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 26px;
      font-weight: 800;
      line-height: 1.25;
      color: #000000;
      letter-spacing: -0.02em;
      margin-bottom: 12px;
    }}

    .meta-bar {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 11.5px;
      color: #444444;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 6px;
      border-top: 1px solid #d0d0d0;
      padding-top: 10px;
      margin-top: 10px;
    }}

    .meta-bar strong {{
      color: #000000;
    }}

    .quote-lead {{
      font-style: italic;
      font-size: 16px;
      line-height: 1.6;
      border-left: 3px solid #000000;
      padding-left: 16px;
      margin: 20px 0;
      color: #222222;
    }}

    h2 {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 18px;
      font-weight: 700;
      color: #000000;
      margin-top: 28px;
      margin-bottom: 12px;
      border-bottom: 1px solid #000000;
      padding-bottom: 4px;
      letter-spacing: -0.01em;
      page-break-after: avoid;
    }}

    h3 {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 15px;
      font-weight: 600;
      color: #111111;
      margin-top: 20px;
      margin-bottom: 8px;
      page-break-after: avoid;
    }}

    p {{
      margin-bottom: 12px;
      text-align: justify;
    }}

    ul, ol {{
      margin-left: 22px;
      margin-bottom: 14px;
    }}

    li {{
      margin-bottom: 6px;
    }}

    .figure-container {{
      margin: 20px 0;
      background: #fafafa;
      border: 1px solid #cccccc;
      border-radius: 4px;
      padding: 10px;
      text-align: center;
      page-break-inside: avoid;
    }}

    .figure-container img {{
      max-width: 100%;
      height: auto;
      border-radius: 2px;
      display: block;
      margin: 0 auto;
      border: 1px solid #e0e0e0;
    }}

    .figure-caption {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 11px;
      color: #555555;
      margin-top: 8px;
      text-align: center;
      font-weight: 600;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 11.5px;
      margin: 18px 0;
      border: 1px solid #000000;
      page-break-inside: avoid;
    }}

    th {{
      background: #000000;
      color: #ffffff;
      text-align: left;
      padding: 7px 9px;
      font-weight: 700;
      letter-spacing: 0.02em;
    }}

    td {{
      padding: 7px 9px;
      border-bottom: 1px solid #e0e0e0;
      vertical-align: top;
      color: #222222;
    }}

    tr:nth-child(even) td {{
      background: #fbfbfb;
    }}

    code {{
      font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, Courier, monospace;
      font-size: 12.5px;
      background: #f4f4f4;
      padding: 1px 4px;
      border-radius: 2px;
      border: 1px solid #e0e0e0;
    }}

    pre {{
      background: #f8f8f8;
      border: 1px solid #cccccc;
      border-left: 3px solid #000000;
      padding: 12px;
      border-radius: 3px;
      overflow-x: auto;
      margin: 16px 0;
      page-break-inside: avoid;
    }}

    pre code {{
      background: transparent;
      padding: 0;
      border: none;
      font-size: 11.5px;
      line-height: 1.45;
    }}

    .callout {{
      background: #f9f9f9;
      border: 1px solid #cccccc;
      border-left: 3.5px solid #000000;
      padding: 12px 16px;
      margin: 16px 0;
      border-radius: 2px;
      font-size: 13.5px;
      page-break-inside: avoid;
    }}

    .callout strong {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      color: #000000;
    }}

    footer {{
      border-top: 1.5px solid #000000;
      margin-top: 32px;
      padding-top: 12px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 10.5px;
      color: #555555;
      display: flex;
      justify-content: space-between;
      align-items: center;
      page-break-before: avoid;
    }}
  </style>
</head>
<body>
  <div class="report-container">
    <header>
      <span class="badge">Technical Architecture Whitepaper</span>
      <h1>Building Meridian: A Deep Dive into a Polyglot Geospatial Intelligence Engine</h1>
      <div class="meta-bar">
        <div><strong>Authors:</strong> Sia Simran A (PES1UG24CS453) &amp; Simret M Kotian (PES1UG24CS456)</div>
        <div><strong>Department:</strong> Computer Science &amp; Engineering · PES University</div>
        <div><strong>Stack:</strong> PostgreSQL 16 · PostGIS · pgvector · MongoDB · Supabase · Next.js 16</div>
      </div>
    </header>

    <div class="quote-lead">
      "Most database tutorials present an artificial dichotomy: you either choose a strict relational database for enterprise consistency, or you abandon structure for a flexible document store. In real-world geospatial systems, you almost always need both."
    </div>

    <h2>1. The Engineering Dilemma: Why One Database Is Never Enough</h2>
    <p>
      When building location-aware software, developers frequently hit an architectural brick wall. On one side of the platform, you have entities that demand unyielding relational rigor: user accounts, password hashes, verified points of interest (POIs), hierarchical taxonomy categories, weekly operating hours, ratings, and role-based permissions. If an opening schedule becomes orphaned or a check-in references a non-existent user, your relational integrity collapses.
    </p>
    <p>
      On the other side of the platform, you have raw movement telemetry: continuous streams of GPS coordinates broadcast from mobile devices or IoT vehicle trackers. These readings arrive in rapid bursts, containing timestamps, coordinates, instantaneous speed, heading, altitude, and volatile hardware states like battery levels.
    </p>

    <div class="callout">
      <strong>The Polyglot Rationale:</strong> Forcing streaming telemetry into relational tables triggers severe write contention and index thrashing across millions of coordinate rows. Conversely, dumping relational business entities into an unstructured NoSQL store causes duplication, orphaned records, and fragile application-level integrity code. Meridian separates these concerns into a clean polyglot persistence architecture.
    </div>

    <h2>2. Conceptual Architecture: The Chen ER Model</h2>
    <p>
      Before writing migrations or defining collections, we modeled our problem space conceptually using classic Chen notation. This maps explicit boundaries between entities, attributes, relationships, and foreign systems.
    </p>

    <div class="figure-container">
      <img src="{chen_b64}" alt="Meridian Conceptual ER Diagram (Chen Notation)" />
      <div class="figure-caption">Figure 1: Meridian Conceptual ER Diagram (Chen Notation) — Modeling Entities, Cardinalities, Weak Entities, and the Polyglot NoSQL Boundary.</div>
    </div>

    <h3>Key Conceptual Highlights:</h3>
    <ul>
      <li><strong>User &amp; Place Associations:</strong> A <code>User</code> authors points of interest (<code>1:N Creates</code>) and records physical visits via <code>CheckIn</code> (<code>1:N Logs</code>).</li>
      <li><strong>Many-to-Many Place Categorization:</strong> A <code>Place</code> can belong to multiple categories simultaneously via the <code>M:N ClassifiedIn</code> relationship, backed by a junction entity.</li>
      <li><strong>Hierarchical Weekly Schedules:</strong> Operating hours exist as a dependent entity (<code>1:N HasSchedule</code>) keyed by day of week and split-shift periods.</li>
      <li><strong>Dual-Track Reviews &amp; Semantic Embeddings:</strong> A review links both to its author and the target venue. It connects <code>1:1 HasVector</code> to a <code>ReviewEmbedding</code> weak entity storing 384-dimensional dense vectors.</li>
      <li><strong>The Polyglot Boundary:</strong> The dashed relationship line from <code>CheckIn</code> to <code>GPSTrace (NoSQL)</code> captures an atomic relational presence event in PostgreSQL, while continuous trajectory samples are absorbed into MongoDB.</li>
    </ul>

    <h2>3. Relational Precision: The 3NF Schema &amp; PostgreSQL Foundation</h2>
    <p>
      To eliminate insertion, update, and deletion anomalies, our PostgreSQL relational schema was decomposed strictly into <strong>Third Normal Form (3NF)</strong>.
    </p>

    <div class="figure-container">
      <img src="{schema_b64}" alt="Meridian Relational Schema 3NF" />
      <div class="figure-caption">Figure 2: Meridian Relational Schema in Third Normal Form (3NF) — Illustrating Functional Dependencies (Red) and Referential Integrity Foreign Keys (Black).</div>
    </div>

    <h3>The 3NF Mathematical Guarantee:</h3>
    <p>
      Every non-prime attribute in our schema is functionally dependent directly on a candidate key with zero partial dependencies (2NF) and zero transitive dependencies (3NF).
    </p>

    <table>
      <thead>
        <tr>
          <th>Table</th>
          <th>Primary Key</th>
          <th>Functional Dependencies (FDs)</th>
          <th>Integrity &amp; Normalization Rationale</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><code>users</code></td>
          <td><code>user_id</code> (UUID)</td>
          <td><code>user_id &rarr; {{email, display_name, password_hash, role, is_active}}</code></td>
          <td>Zero transitive dependencies. Lowercase unique email index enforced.</td>
        </tr>
        <tr>
          <td><code>auth_sessions</code></td>
          <td><code>session_id</code> (UUID)</td>
          <td><code>session_id &rarr; {{user_id, expires_at, revoked_at}}</code></td>
          <td>Isolates volatile session lifecycle from primary user credentials.</td>
        </tr>
        <tr>
          <td><code>places</code></td>
          <td><code>place_id</code> (UUID)</td>
          <td><code>place_id &rarr; {{name, description, location, time_zone, created_by_user}}</code></td>
          <td>Operating schedules and categories decoupled to child tables.</td>
        </tr>
        <tr>
          <td><code>place_categories</code></td>
          <td><code>(place_id, category_id)</code></td>
          <td>All-key relation</td>
          <td>Enforces many-to-many junction without insertion/deletion anomalies.</td>
        </tr>
        <tr>
          <td><code>place_weekly_hours</code></td>
          <td><code>(place_id, iso_weekday, period_no)</code></td>
          <td><code>PK &rarr; {{is_closed, opens_at, closes_at}}</code></td>
          <td>Composite key eliminates partial dependencies. Validates weekday (1-7).</td>
        </tr>
        <tr>
          <td><code>reviews</code></td>
          <td><code>review_id</code> (UUID)</td>
          <td><code>review_id &rarr; {{place_id, author_user_id, rating, body, status}}</code></td>
          <td>Foreign keys enforce author and venue existence. Rating checked [1..5].</td>
        </tr>
        <tr>
          <td><code>review_embeddings</code></td>
          <td><code>review_id</code> (UUID)</td>
          <td><code>review_id &rarr; {{embedding, model_name, model_revision}}</code></td>
          <td>Weak entity isolating 384-dimensional dense vectors via <code>pgvector</code>.</td>
        </tr>
      </tbody>
    </table>

    <h2>4. PostgreSQL, PostGIS &amp; Semantic Intelligence</h2>
    <p>
      Planar calculations skew over real geographic distances. Earth is an oblate spheroid, not a Euclidean plane. Meridian utilizes PostGIS <code>geography(Point, 4326)</code> to perform geodesically accurate calculations based on the WGS 84 standard.
    </p>
    <pre><code>CREATE TABLE places (
    place_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL,
    location geography(Point, 4326) NOT NULL,
    ...
);
-- Multi-dimensional R-Tree spatial indexing
CREATE INDEX places_location_gist_idx ON places USING gist (location);</code></pre>

    <p>
      Spatial searches utilize <code>ST_DWithin</code>, allowing PostGIS to traverse the hierarchical GiST index and prune millions of coordinates in logarithmic $O(\\log N)$ time before calculating exact geodesic distances in meters:
    </p>
    <pre><code>SELECT p.place_id, p.name,
       ROUND(ST_Distance(p.location, ST_SetSRID(ST_MakePoint($1, $2), 4326)::geography)::numeric, 1) AS distance_meters
FROM places p
WHERE p.is_active = true
  AND ST_DWithin(p.location, ST_SetSRID(ST_MakePoint($1, $2), 4326)::geography, $3)
ORDER BY distance_meters ASC LIMIT $4;</code></pre>

    <h2>5. MongoDB &amp; Telemetry Ingestion Engine</h2>
    <p>
      High-frequency GPS readings arrive as continuous time-series arrays. In MongoDB, an entire movement session is stored as a single document inside <code>gps_traces</code> with embedded coordinate readings:
    </p>
    <pre><code>{{
  "_id": ObjectId("673f1a2b9c8d7e6f5a4b3c2d"),
  "userId": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d", // Polyglot foreign reference
  "deviceId": "scooter-bengaluru-04",
  "batteryLevel": 88,
  "points": [
    {{ "latitude": 12.9716, "longitude": 77.5946, "timestamp": ISODate("2026-11-20T10:00:00Z"), "speed": 12.4 }},
    {{ "latitude": 12.9721, "longitude": 77.5951, "timestamp": ISODate("2026-11-20T10:00:15Z"), "speed": 14.8 }}
  ],
  "createdAt": ISODate("2026-11-20T10:00:00Z")
}}</code></pre>
    <p>
      Integrity is strictly guarded using engine-level <strong><code>$jsonSchema</code> BSON validation</strong> and optimized with compound temporal indexes (<code>userId: 1, createdAt: -1</code>) and spatial <code>2dsphere</code> indexing. Multi-stage aggregation pipelines process fleet averages and daily distributions server-side without transferring megabytes of raw points over the wire.
    </p>

    <h2>6. The Dynamic Superstructure: Next.js 16 &amp; Supabase</h2>
    <p>
      How do these two disparate database paradigms operate as a unified, reactive web platform?
    </p>
    <ul>
      <li><strong>Supabase (Dynamic Cloud Postgres):</strong> Supabase powers our cloud database layer. It provisions PostGIS and pgvector with zero devops overhead. Crucially, Supabase provides connection pooling (via Supavisor/PgBouncer) which multiplexes incoming serverless web requests into a persistent pool of physical connections. Our connection module (<code>src/lib/db.ts</code>) automatically handles SSL handshakes and connection reuse.</li>
      <li><strong>Next.js 16 App Router:</strong> Server Route Handlers (under <code>src/app/api/</code>) act as the polyglot orchestration bridge. A single HTTP request to <code>/api/traces/[id]</code> reads the coordinate array from MongoDB, queries author and check-in metadata from Supabase/PostgreSQL, runs Haversine calculations, and returns a clean, typed JSON object.</li>
      <li><strong>Dynamic UI (React 19, Leaflet, Recharts):</strong> Dynamic client components draw real-time interactive vector routes on OpenStreetMap tiles, compute map viewport bounding boxes on the fly, and render fluid velocity curves.</li>
    </ul>

    <h2>7. Summary &amp; Conclusion</h2>
    <p>
      Meridian demonstrates that real-world geospatial systems do not need to compromise between structural integrity and ingest throughput. By combining PostgreSQL’s mathematical rigor in 3NF with MongoDB’s flexible document model, and binding them through Supabase and Next.js 16, Meridian achieves high performance, clean architecture, and instant scalability.
    </p>

    <footer>
      <div>Meridian Geospatial Platform · PES University · DBMS Project</div>
      <div>Sia Simran A &amp; Simret M Kotian · 2026</div>
    </footer>
  </div>
</body>
</html>"""

    html_file = os.path.join(docs_dir, "report_printable.html")
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_template)
    print(f"Generated printable HTML: {html_file}")

    # Also update docs/report.html and public/report.html
    with open(os.path.join(docs_dir, "report.html"), "w", encoding="utf-8") as f:
        f.write(html_template)
    with open(os.path.join(base_dir, "public", "report.html"), "w", encoding="utf-8") as f:
        f.write(html_template)

    # Now run Chrome to render PDF
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    browser = chrome_path if os.path.exists(chrome_path) else edge_path

    pdf_output_docs = os.path.join(docs_dir, "Meridian_Geospatial_Platform_Technical_Report.pdf")
    pdf_output_root = os.path.join(base_dir, "Meridian_Geospatial_Platform_Technical_Report.pdf")
    pdf_output_public = os.path.join(base_dir, "public", "Meridian_Geospatial_Platform_Technical_Report.pdf")

    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_output_docs}",
        html_file
    ]

    print(f"Running headless browser: {' '.join(cmd[:4])} ...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(pdf_output_docs):
        # copy to root and public
        import shutil
        shutil.copyfile(pdf_output_docs, pdf_output_root)
        shutil.copyfile(pdf_output_docs, pdf_output_public)
        size_kb = os.path.getsize(pdf_output_docs) / 1024
        print(f"SUCCESS! PDF created: {pdf_output_docs} ({size_kb:.1f} KB)")
        print(f"Copied to root: {pdf_output_root}")
        print(f"Copied to public: {pdf_output_public}")
    else:
        print("Error generating PDF:", res.stderr, res.stdout)

if __name__ == "__main__":
    generate_pdf()
