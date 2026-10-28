"""
Script to generate schema_documentation.docx with ER diagram, data dictionary,
relationship matrix, and normalization explanation.
"""

import os  # noqa: I001
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: I001
import matplotlib.patches as patches  # noqa: PLR0402
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL  # noqa: F401
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

DOCX_PATH = "schema_documentation.docx"
DIAGRAM_PATH = "hotel_portal_er_diagram.png"

# -------------------------------------------------------------
# 1. ER DIAGRAM GENERATION
# -------------------------------------------------------------


def generate_er_diagram(output_path=DIAGRAM_PATH):
    fig, ax = plt.subplots(figsize=(18, 14), dpi=300)
    fig.patch.set_facecolor("#F4F6F9")
    ax.set_facecolor("#F4F6F9")
    ax.axis("off")

    def draw_box(x, y, w, h, title, fields, header_color="#1B365D", subtitle=""):
        # Header Box
        header_h = 0.45
        hdr = patches.FancyBboxPatch(
            (x, y + h - header_h),
            w,
            header_h,
            boxstyle="round,pad=0.01,rounding_size=0.06",
            facecolor=header_color,
            edgecolor="#1B365D",
            linewidth=1.5,
            zorder=4,
        )
        ax.add_patch(hdr)
        ax.text(
            x + w / 2,
            y + h - header_h / 2,
            title,
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
            fontsize=9.5,
            zorder=5,
        )

        # Body Box
        body = patches.FancyBboxPatch(
            (x, y),
            w,
            h - header_h,
            boxstyle="round,pad=0.01,rounding_size=0.06",
            facecolor="#FFFFFF",
            edgecolor="#BDC3C7",
            linewidth=1.2,
            zorder=2,
        )
        ax.add_patch(body)

        # Fields Text
        line_y = y + h - header_h - 0.22
        for f in fields:
            if "PK" in f:
                color = "#C0392B"
                weight = "bold"
            elif "FK" in f:
                color = "#2980B9"
                weight = "bold"
            elif "(UQ)" in f or "UNIQUE" in f:
                color = "#8E44AD"
                weight = "semibold"
            else:
                color = "#2C3E50"
                weight = "normal"

            ax.text(
                x + 0.12,
                line_y,
                f,
                ha="left",
                va="center",
                fontsize=7.8,
                color=color,
                fontweight=weight,
                zorder=5,
            )
            line_y -= 0.21

    # Entity coordinates: (x, y, w, h, title, fields, color)
    entities = {
        "permissions": (
            0.6,
            10.4,
            2.9,
            1.8,
            "permissions",
            [
                "PK  id : INT UNSIGNED",
                "    code : VARCHAR(100) (UQ)",
                "    description : VARCHAR(255)",
            ],
            "#1B365D",
        ),
        "role_permissions": (
            4.4,
            10.4,
            3.0,
            1.8,
            "role_permissions",
            [
                "PK, FK  role_id : INT UNSIGNED",
                "PK, FK  permission_id : INT UNSIGNED",
                "    * Composite PK (links roles & perm)",
            ],
            "#2C3E50",
        ),
        "roles": (
            8.4,
            10.4,
            3.0,
            1.8,
            "roles",
            [
                "PK  id : INT UNSIGNED",
                "    name : VARCHAR(50) (UQ)",
                "    description : VARCHAR(255)",
            ],
            "#1B365D",
        ),
        "user_roles": (
            8.4,
            7.3,
            3.0,
            1.8,
            "user_roles",
            [
                "PK, FK  user_id : INT UNSIGNED",
                "PK, FK  role_id : INT UNSIGNED",
                "    * Composite PK (links users & roles)",
            ],
            "#2C3E50",
        ),
        "users": (
            4.2,
            5.8,
            3.3,
            3.5,
            "users",
            [
                "PK  id : INT UNSIGNED",
                "    username : VARCHAR(50) (UQ)",
                "    email : VARCHAR(100) (UQ)",
                "    password_hash : VARCHAR(255)",
                "    is_active : BOOLEAN (DEF TRUE)",
                "    last_login_at : DATETIME",
                "    created_at : DATETIME",
                "    updated_at : DATETIME (ON UPDATE)",
            ],
            "#1B365D",
        ),
        "guests": (
            0.6,
            6.2,
            2.9,
            2.6,
            "guests",
            [
                "PK  id : INT UNSIGNED",
                "FK  user_id : INT UN (UQ, 1:1)",
                "    first_name : VARCHAR(50)",
                "    last_name : VARCHAR(50)",
                "    phone : VARCHAR(20)",
                "    address : VARCHAR(255)",
                "    created_at, updated_at",
            ],
            "#1B365D",
        ),
        "audit_logs": (
            0.6,
            1.2,
            3.2,
            3.2,
            "audit_logs (Append-Only)",
            [
                "PK  id : BIGINT UNSIGNED",
                "FK  user_id : INT UNSIGNED (SET NULL)",
                "    action : VARCHAR(30)",
                "    entity_name : VARCHAR(50)",
                "    entity_id : INT UNSIGNED",
                "    old_values : JSON",
                "    new_values : JSON",
                "    ip_address : VARCHAR(45)",
                "    created_at : DATETIME (INDEXED)",
            ],
            "#4A6572",
        ),
        "room_types": (
            13.6,
            9.8,
            3.4,
            2.5,
            "room_types",
            [
                "PK  id : INT UNSIGNED",
                "    name : VARCHAR(50) (UQ)",
                "    description : VARCHAR(255)",
                "    capacity : TINYINT UN (>0)",
                "    nightly_rate : DECIMAL(10,2) (>=0)",
            ],
            "#1B365D",
        ),
        "rooms": (
            13.6,
            6.2,
            3.4,
            2.4,
            "rooms",
            [
                "PK  id : INT UNSIGNED",
                "    room_number : VARCHAR(10) (UQ)",
                "    floor : TINYINT",
                "FK  room_type_id : INT UN (RESTRICT)",
                "    is_in_service : BOOLEAN (DEF TRUE)",
                "    * availability dynamically calculated",
            ],
            "#1B365D",
        ),
        "reservations": (
            8.4,
            1.4,
            3.6,
            3.9,
            "reservations",
            [
                "PK  id : INT UNSIGNED",
                "    booking_reference : VARCHAR(20) (UQ)",
                "FK  guest_id : INT UN (RESTRICT)",
                "FK  room_id : INT UN (RESTRICT)",
                "    check_in, check_out : DATE",
                "    rate_at_booking : DECIMAL(10,2)",
                "    status : VARCHAR(20) (CHECK 5 val)",
                "FK  created_by : INT UN (users.id)",
                "    created_at, updated_at",
                "    * CHECK(check_out > check_in)",
                "    * INDEX(room_id, in, out)",
            ],
            "#1B365D",
        ),
        "service_categories": (
            13.6,
            3.5,
            3.4,
            1.6,
            "service_categories",
            [
                "PK  id : INT UNSIGNED",
                "    name : VARCHAR(50) (UQ)",
                "    (housekeeping, maintenance, laundry)",
            ],
            "#1B365D",
        ),
        "service_requests": (
            13.6,
            0.4,
            3.6,
            2.7,
            "service_requests",
            [
                "PK  id : INT UNSIGNED",
                "FK  reservation_id : INT UN (RESTRICT)",
                "FK  category_id : INT UN (RESTRICT)",
                "    description : TEXT",
                "FK  assigned_to : INT UN (SET NULL)",
                "    status : VARCHAR(20) (CHECK 4 val)",
                "    created_at, updated_at, completed_at",
            ],
            "#1B365D",
        ),
    }

    for k, (x, y, w, h, title, fields, color) in entities.items():  # noqa: PERF102
        draw_box(x, y, w, h, title, fields, color)

    def draw_rel(p1, p2, label="", rad=0.0, color="#34495E", style="-"):
        ax.annotate(
            "",
            xy=p2,
            xytext=p1,
            arrowprops=dict(  # noqa: C408
                arrowstyle="-|>",
                color=color,
                lw=1.6,
                linestyle=style,
                shrinkA=5,
                shrinkB=5,
                connectionstyle=f"arc3,rad={rad}" if rad != 0 else "arc3",
            ),
            zorder=6,
        )
        if label:
            mx = (p1[0] + p2[0]) / 2 + (0.1 if rad == 0 else 0.0)
            my = (p1[1] + p2[1]) / 2 + (0.15 if rad == 0 else 0.2)
            ax.text(
                mx,
                my,
                label,
                fontsize=8,
                color="#2C3E50",
                fontweight="bold",
                bbox=dict(  # noqa: C408
                    boxstyle="round,pad=0.2",
                    facecolor="#FFFFFF",
                    edgecolor="#BDC3C7",
                    alpha=0.9,
                ),
                ha="center",
                va="center",
                zorder=7,
            )

    # 1. permissions 1:N role_permissions
    draw_rel((3.5, 11.3), (4.4, 11.3), "1:N", color="#2980B9")
    # 2. roles 1:N role_permissions
    draw_rel((8.4, 11.3), (7.4, 11.3), "1:N", color="#2980B9")
    # 3. roles 1:N user_roles
    draw_rel((9.9, 10.4), (9.9, 9.1), "1:N", color="#2980B9")
    # 4. users 1:N user_roles
    draw_rel((7.5, 8.2), (8.4, 8.2), "1:N", color="#2980B9")
    # 5. users 1:1 guests
    draw_rel((4.2, 7.5), (3.5, 7.5), "1:1", color="#27AE60")
    # 6. room_types 1:N rooms
    draw_rel((15.3, 9.8), (15.3, 8.6), "1:N", color="#2980B9")
    # 7. guests 1:N reservations
    draw_rel((2.0, 6.2), (8.4, 3.6), "1:N", rad=0.15, color="#8E44AD")
    # 8. rooms 1:N reservations
    draw_rel((13.6, 7.0), (12.0, 4.3), "1:N", rad=0.12, color="#E67E22")
    # 9. users 1:N reservations (creator)
    draw_rel((6.0, 5.8), (8.4, 4.5), "1:N (creator)", rad=-0.1, color="#16A085")
    # 10. users 1:N audit_logs
    draw_rel((4.5, 5.8), (2.8, 4.4), "1:N", rad=0.08, color="#7F8C8D")
    # 11. reservations 1:N service_requests
    draw_rel((12.0, 2.5), (13.6, 2.0), "1:N", color="#2980B9")
    # 12. service_categories 1:N service_requests
    draw_rel((15.3, 3.5), (15.3, 3.1), "1:N", color="#2980B9")
    # 13. users 1:N service_requests (assigned staff)
    draw_rel(
        (7.5, 6.2), (13.6, 1.2), "1:N (staff)", rad=-0.25, color="#D35400", style="--"
    )

    # Legend & Title
    plt.xlim(0, 18)
    plt.ylim(0, 13)
    ax.text(
        9.0,
        12.5,
        "HOTEL PORTAL DATABASE - ENTITY RELATIONSHIP DIAGRAM",
        fontsize=16,
        fontweight="bold",
        ha="center",
        va="center",
        color="#1B365D",
    )
    ax.text(
        9.0,
        12.15,
        "MySQL 8.0 | InnoDB Engine | utf8mb4 Charset | SQLAlchemy 2.0 ORM Schema",
        fontsize=10.5,
        fontstyle="italic",
        ha="center",
        va="center",
        color="#555555",
    )

    # Legend Box
    leg_box = patches.FancyBboxPatch(
        (0.6, 12.0),
        3.5,
        0.8,
        boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor="#FFFFFF",
        edgecolor="#BDC3C7",
        linewidth=1.0,
        zorder=8,
    )
    ax.add_patch(leg_box)
    ax.text(
        0.75, 12.55, "LEGEND:", fontweight="bold", fontsize=8, color="#1B365D", zorder=9
    )
    ax.text(
        0.75,
        12.35,
        "• PK: Primary Key   • FK: Foreign Key",
        fontsize=7.5,
        color="#C0392B",
        zorder=9,
    )
    ax.text(
        0.75,
        12.15,
        "• (UQ): Unique   • Solid: Direct FK   • Dashed: Role-based FK",
        fontsize=7,
        color="#2C3E50",
        zorder=9,
    )

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"ER diagram saved to {output_path}")


# -------------------------------------------------------------
# 2. WORD DOCUMENT GENERATOR
# -------------------------------------------------------------


def set_cell_background(cell, hex_color):
    tcPr = cell._element.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [
        ("w:top", top),
        ("w:bottom", bottom),
        ("w:left", left),
        ("w:right", right),
    ]:
        node = OxmlElement(m)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def style_table_header(row, col_widths=None):
    for idx, cell in enumerate(row.cells):
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.name = "Arial"
                run.font.size = Pt(9)
        if col_widths and idx < len(col_widths):
            cell.width = Inches(col_widths[idx])


def style_table_data(row, is_even=False, col_widths=None):
    bg_color = "F8F9FA" if is_even else "FFFFFF"
    for idx, cell in enumerate(row.cells):
        set_cell_background(cell, bg_color)
        set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(8.5)
                run.font.color.rgb = RGBColor(50, 50, 50)
        if col_widths and idx < len(col_widths):
            cell.width = Inches(col_widths[idx])


def add_heading_with_spacing(doc, text, level):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(6)
    for r in h.runs:
        r.font.name = "Arial"
        if level == 1:
            r.font.color.rgb = RGBColor(27, 54, 93)
            r.font.size = Pt(16)
        elif level == 2:
            r.font.color.rgb = RGBColor(41, 128, 185)
            r.font.size = Pt(13)
        elif level == 3:
            r.font.color.rgb = RGBColor(44, 62, 80)
            r.font.size = Pt(11)
    return h


def add_callout(doc, text, title="DESIGN NOTE:"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "EDF4FA")
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)

    # Left border styling
    tcPr = cell._element.get_or_add_tcPr()
    tcBorders = parse_xml(
        f"<w:tcBorders {nsdecls('w')}>\n"
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="1B365D"/>\n'
        f'  <w:top w:val="none"/>\n'
        f'  <w:right w:val="none"/>\n'
        f'  <w:bottom w:val="none"/>\n'
        f"</w:tcBorders>"
    )
    tcPr.append(tcBorders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r1 = p.add_run(f"{title} ")
    r1.font.bold = True
    r1.font.name = "Arial"
    r1.font.size = Pt(9)
    r1.font.color.rgb = RGBColor(27, 54, 93)

    r2 = p.add_run(text)
    r2.font.italic = True
    r2.font.name = "Arial"
    r2.font.size = Pt(9)
    r2.font.color.rgb = RGBColor(60, 60, 60)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(4)
    p_after.paragraph_format.space_after = Pt(4)


def build_schema_documentation():
    # 1. Make diagram first
    generate_er_diagram(DIAGRAM_PATH)

    doc = Document()

    # Page Margins
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    # ---------------------------------------------------------
    # COVER / HEADER
    # ---------------------------------------------------------
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(12)
    title_p.paragraph_format.space_after = Pt(2)
    run_title = title_p.add_run("Hotel Portal Database")
    run_title.font.name = "Arial"
    run_title.font.size = Pt(24)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(27, 54, 93)

    subtitle_p = doc.add_paragraph()
    subtitle_p.paragraph_format.space_before = Pt(0)
    subtitle_p.paragraph_format.space_after = Pt(12)
    run_sub = subtitle_p.add_run(
        "Technical Architecture, ER Diagram, Data Dictionary, and Normalization Analysis"
    )
    run_sub.font.name = "Arial"
    run_sub.font.size = Pt(12)
    run_sub.font.color.rgb = RGBColor(100, 110, 120)

    # Metadata bar table
    meta_table = doc.add_table(rows=1, cols=4)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ("Database:", "hotel_portal"),
        ("Engine / Charset:", "InnoDB / utf8mb4"),
        ("Target Platform:", "MySQL 8.0+"),
        ("ORM / Tooling:", "SQLAlchemy 2.0 / Alembic"),
    ]
    for i, (k, v) in enumerate(meta_data):
        cell = meta_table.cell(0, i)
        set_cell_background(cell, "F0F4F8")
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rk = p.add_run(f"{k}\n")
        rk.font.name = "Arial"
        rk.font.size = Pt(8)
        rk.font.bold = True
        rk.font.color.rgb = RGBColor(27, 54, 93)
        rv = p.add_run(v)
        rv.font.name = "Arial"
        rv.font.size = Pt(8)
        rv.font.color.rgb = RGBColor(60, 60, 60)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # ---------------------------------------------------------
    # SECTION 1: SYSTEM OVERVIEW & ER DIAGRAM
    # ---------------------------------------------------------
    add_heading_with_spacing(
        doc, "1. System Overview & Entity-Relationship Diagram", level=1
    )

    overview_text = (
        "The hotel_portal database provides a robust, enterprise-grade relational backend for the Intelligent "
        "Hotel Reservation and Guest Service Portal. Engineered for MySQL 8 using the InnoDB transactional storage "
        "engine and utf8mb4 encoding, the schema enforces strict data integrity via declarative primary keys, foreign "
        "key constraints with cascade and restrict policies, domain check constraints, multi-column indexes, and "
        "immutable audit logging. All models are mapped through SQLAlchemy 2.0 ORM with bidirectional back_populates "
        "and registered under Alembic for automated migrations."
    )
    p_ov = doc.add_paragraph(overview_text)
    p_ov.paragraph_format.space_after = Pt(10)

    # Embed ER Diagram image
    if os.path.exists(DIAGRAM_PATH):
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        doc.add_picture(DIAGRAM_PATH, width=Inches(6.9))
        p_cap = doc.add_paragraph(
            "Figure 1.1: Complete Entity-Relationship Diagram showing all 12 tables and cardinality relations."
        )
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(4)
        p_cap.paragraph_format.space_after = Pt(14)
        for r in p_cap.runs:
            r.font.name = "Arial"
            r.font.size = Pt(8.5)
            r.font.italic = True
            r.font.color.rgb = RGBColor(120, 120, 120)

    # ---------------------------------------------------------
    # SECTION 2: DATA DICTIONARY
    # ---------------------------------------------------------
    add_heading_with_spacing(doc, "2. Comprehensive Data Dictionary", level=1)

    p_dd = doc.add_paragraph(
        "This section details the specification of all 12 database tables, enumerating each column's identifier, "
        "data type, constraints (Primary Key, Foreign Key, Unique, Not Null, Default, Check), and associated business logic."
    )
    p_dd.paragraph_format.space_after = Pt(10)

    tables_data = [
        {
            "name": "1. users",
            "desc": "Core authentication table storing user identities, credentials, account status, and timestamps.",
            "note": "Root entity for staff, administrators, and guest accounts. M:N with roles; 1:1 with guests.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for user account.",
                ),
                (
                    "username",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Login handle for the account.",
                ),
                (
                    "email",
                    "VARCHAR(100)",
                    "NOT NULL, UNIQUE",
                    "Official email address used for contact and login.",
                ),
                (
                    "password_hash",
                    "VARCHAR(255)",
                    "NOT NULL",
                    "Cryptographic hash of the user password.",
                ),
                (
                    "is_active",
                    "BOOLEAN",
                    "NOT NULL, DEFAULT TRUE",
                    "Flag denoting active or suspended account status.",
                ),
                (
                    "last_login_at",
                    "DATETIME",
                    "NULL",
                    "Timestamp of the user's most recent successful authentication.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Audit timestamp of user creation.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Automatic timestamp of last row modification.",
                ),
            ],
        },
        {
            "name": "2. roles",
            "desc": "Role-Based Access Control (RBAC) role definition catalog.",
            "note": "Standard roles: 'guest', 'reception_staff', 'administrator'.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for the role.",
                ),
                (
                    "name",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Distinct role name (e.g. guest, reception_staff, administrator).",
                ),
                (
                    "description",
                    "VARCHAR(255)",
                    "NULL",
                    "Detailed narrative of duties and access permissions for this role.",
                ),
            ],
        },
        {
            "name": "3. permissions",
            "desc": "Fine-grained system privileges and functional authorization codes.",
            "note": "Granular capability tokens assigned to roles (e.g. reservation.create, room.manage).",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for the permission.",
                ),
                (
                    "code",
                    "VARCHAR(100)",
                    "NOT NULL, UNIQUE",
                    "Machine-readable permission identifier (e.g. reservation.create).",
                ),
                (
                    "description",
                    "VARCHAR(255)",
                    "NULL",
                    "Human-readable explanation of granted capability.",
                ),
            ],
        },
        {
            "name": "4. user_roles",
            "desc": "Pure association table establishing Many-to-Many (M:N) link between users and roles.",
            "note": "Composite primary key (user_id, role_id). Cascades row deletions on both sides.",
            "cols": [
                (
                    "user_id",
                    "INTEGER UNSIGNED",
                    "PK, FK -> users.id, ON DELETE CASCADE, NOT NULL",
                    "Foreign key referencing target user.",
                ),
                (
                    "role_id",
                    "INTEGER UNSIGNED",
                    "PK, FK -> roles.id, ON DELETE CASCADE, NOT NULL",
                    "Foreign key referencing assigned role.",
                ),
            ],
        },
        {
            "name": "5. role_permissions",
            "desc": "Pure association table establishing Many-to-Many (M:N) link between roles and permissions.",
            "note": "Composite primary key (role_id, permission_id). Cascades row deletions on both sides.",
            "cols": [
                (
                    "role_id",
                    "INTEGER UNSIGNED",
                    "PK, FK -> roles.id, ON DELETE CASCADE, NOT NULL",
                    "Foreign key referencing target role.",
                ),
                (
                    "permission_id",
                    "INTEGER UNSIGNED",
                    "PK, FK -> permissions.id, ON DELETE CASCADE, NOT NULL",
                    "Foreign key referencing granted permission.",
                ),
            ],
        },
        {
            "name": "6. guests",
            "desc": "Extended personal customer profile for users registered as guests.",
            "note": "Strict 1:1 relationship with users table via UNIQUE user_id with ON DELETE RESTRICT.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for the guest profile.",
                ),
                (
                    "user_id",
                    "INTEGER UNSIGNED",
                    "FK -> users.id, NOT NULL, UNIQUE, ON DELETE RESTRICT",
                    "One-to-one foreign key link to users table.",
                ),
                ("first_name", "VARCHAR(50)", "NOT NULL", "Guest legal given name."),
                ("last_name", "VARCHAR(50)", "NOT NULL", "Guest legal family name."),
                (
                    "phone",
                    "VARCHAR(20)",
                    "NOT NULL",
                    "Primary contact telephone number.",
                ),
                (
                    "address",
                    "VARCHAR(255)",
                    "NULL",
                    "Residential or billing street address.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Timestamp of profile creation.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Automatic timestamp of last profile update.",
                ),
            ],
        },
        {
            "name": "7. room_types",
            "desc": "Categorization of room configurations, occupancy capacities, and baseline tariff rates.",
            "note": "Contains business check constraints: capacity > 0 and nightly_rate >= 0.00.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for room classification.",
                ),
                (
                    "name",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Classification name (e.g. Standard King, Deluxe Suite, Penthouse).",
                ),
                (
                    "description",
                    "VARCHAR(255)",
                    "NULL",
                    "Narrative describing room features, views, and amenities.",
                ),
                (
                    "capacity",
                    "TINYINT UNSIGNED",
                    "NOT NULL, CHECK (capacity > 0)",
                    "Maximum allowable guest count for this room category.",
                ),
                (
                    "nightly_rate",
                    "DECIMAL(10,2)",
                    "NOT NULL, CHECK (nightly_rate >= 0)",
                    "Current standard baseline daily booking price.",
                ),
            ],
        },
        {
            "name": "8. rooms",
            "desc": "Physical hotel inventory units associated with a specific room classification.",
            "note": "Availability is NOT stored on this table; it is dynamically calculated from reservations.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for the physical room unit.",
                ),
                (
                    "room_number",
                    "VARCHAR(10)",
                    "NOT NULL, UNIQUE",
                    "Visible room door identifier/number (e.g. 101, 402B).",
                ),
                ("floor", "TINYINT", "NULL", "Floor level inside the hotel building."),
                (
                    "room_type_id",
                    "INTEGER UNSIGNED",
                    "FK -> room_types.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing room classification.",
                ),
                (
                    "is_in_service",
                    "BOOLEAN",
                    "NOT NULL, DEFAULT TRUE",
                    "Operational status (TRUE = operational, FALSE = under maintenance).",
                ),
            ],
        },
        {
            "name": "9. reservations",
            "desc": "Guest booking records spanning a stay period with locked pricing snapshot.",
            "note": "Multi-column index on (room_id, check_in, check_out) facilitates high-speed collision detection.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for reservation.",
                ),
                (
                    "booking_reference",
                    "VARCHAR(20)",
                    "NOT NULL, UNIQUE",
                    "Customer-facing alphanumeric reference code (e.g. BK-2026-9042).",
                ),
                (
                    "guest_id",
                    "INTEGER UNSIGNED",
                    "FK -> guests.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing guest placing reservation.",
                ),
                (
                    "room_id",
                    "INTEGER UNSIGNED",
                    "FK -> rooms.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing assigned physical room.",
                ),
                ("check_in", "DATE", "NOT NULL", "Scheduled arrival date."),
                (
                    "check_out",
                    "DATE",
                    "NOT NULL",
                    "Scheduled departure date (CHECK: check_out > check_in).",
                ),
                (
                    "rate_at_booking",
                    "DECIMAL(10,2)",
                    "NOT NULL",
                    "Locked monetary price at booking (immutable price snapshot).",
                ),
                (
                    "status",
                    "VARCHAR(20)",
                    "NOT NULL, DEFAULT 'Pending', CHECK IN (...)",
                    "Booking state: Pending, Confirmed, Checked-in, Checked-out, Cancelled.",
                ),
                (
                    "created_by",
                    "INTEGER UNSIGNED",
                    "FK -> users.id, NOT NULL, ON DELETE RESTRICT",
                    "Staff or guest user ID that originated the reservation.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Timestamp of reservation creation.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Automatic timestamp of last reservation update.",
                ),
            ],
        },
        {
            "name": "10. service_categories",
            "desc": "Classification lookup for guest service requests.",
            "note": "Standard categories: housekeeping, maintenance, laundry.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for service classification.",
                ),
                (
                    "name",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Service type name (e.g. housekeeping, maintenance, laundry).",
                ),
            ],
        },
        {
            "name": "11. service_requests",
            "desc": "Operational tickets generated against reservations for maintenance, housekeeping, or room service.",
            "note": "Foreign key assigned_to references staff users.id with ON DELETE SET NULL to preserve tickets.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Unique surrogate primary key for service ticket.",
                ),
                (
                    "reservation_id",
                    "INTEGER UNSIGNED",
                    "FK -> reservations.id, NOT NULL, ON DELETE RESTRICT",
                    "Active reservation associated with this request.",
                ),
                (
                    "category_id",
                    "INTEGER UNSIGNED",
                    "FK -> service_categories.id, NOT NULL, ON DELETE RESTRICT",
                    "Classification of service requested.",
                ),
                (
                    "description",
                    "TEXT",
                    "NOT NULL",
                    "Comprehensive narrative of guest issue or request.",
                ),
                (
                    "assigned_to",
                    "INTEGER UNSIGNED",
                    "FK -> users.id, NULL, ON DELETE SET NULL",
                    "Staff member user assigned to fulfill ticket.",
                ),
                (
                    "status",
                    "VARCHAR(20)",
                    "NOT NULL, DEFAULT 'Submitted', CHECK IN (...)",
                    "Workflow state: Submitted, Assigned, In Progress, Completed.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Ticket submission timestamp.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Timestamp of last status or ticket change.",
                ),
                (
                    "completed_at",
                    "DATETIME",
                    "NULL",
                    "Timestamp of ticket closure/fulfillment.",
                ),
            ],
        },
        {
            "name": "12. audit_logs",
            "desc": "Append-only, immutable enterprise audit ledger capturing system-wide data mutations.",
            "note": "Records are never updated or deleted. Indexed on (entity_name, entity_id), (user_id), and (created_at).",
            "cols": [
                (
                    "id",
                    "BIGINT UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "High-capacity surrogate primary key for high-volume logs.",
                ),
                (
                    "user_id",
                    "INTEGER UNSIGNED",
                    "FK -> users.id, NULL, ON DELETE SET NULL",
                    "Actor who performed the logged action (NULL for system actions).",
                ),
                (
                    "action",
                    "VARCHAR(30)",
                    "NOT NULL",
                    "Operation type: LOGIN, CREATE, UPDATE, DELETE, STATUS_CHANGE.",
                ),
                (
                    "entity_name",
                    "VARCHAR(50)",
                    "NOT NULL",
                    "Target database table affected (e.g. reservations, rooms).",
                ),
                (
                    "entity_id",
                    "INTEGER UNSIGNED",
                    "NULL",
                    "Primary key value of affected database record.",
                ),
                (
                    "old_values",
                    "JSON",
                    "NULL",
                    "Pre-mutation column state snapshot serialized as JSON.",
                ),
                (
                    "new_values",
                    "JSON",
                    "NULL",
                    "Post-mutation column state snapshot serialized as JSON.",
                ),
                (
                    "ip_address",
                    "VARCHAR(45)",
                    "NULL",
                    "Client IPv4 or IPv6 address originating the transaction.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Immutable capture timestamp.",
                ),
            ],
        },
    ]

    col_widths = [1.2, 1.3, 2.2, 2.2]

    for t in tables_data:
        add_heading_with_spacing(doc, t["name"], level=2)
        p_desc = doc.add_paragraph(f"{t['desc']}")
        p_desc.paragraph_format.space_after = Pt(2)

        tbl = doc.add_table(rows=1 + len(t["cols"]), cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

        # Header
        hdr_cells = tbl.rows[0].cells
        hdr_cells[0].paragraphs[0].text = "Column"
        hdr_cells[1].paragraphs[0].text = "Data Type"
        hdr_cells[2].paragraphs[0].text = "Constraints"
        hdr_cells[3].paragraphs[0].text = "Description & Logic"
        style_table_header(tbl.rows[0], col_widths)

        # Rows
        for r_idx, c in enumerate(t["cols"]):
            row_cells = tbl.rows[r_idx + 1].cells
            row_cells[0].paragraphs[0].text = c[0]
            row_cells[1].paragraphs[0].text = c[1]
            row_cells[2].paragraphs[0].text = c[2]
            row_cells[3].paragraphs[0].text = c[3]
            style_table_data(
                tbl.rows[r_idx + 1], is_even=(r_idx % 2 == 1), col_widths=col_widths
            )

        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        add_callout(doc, t["note"], title="ARCHITECTURAL NOTE:")

    # ---------------------------------------------------------
    # SECTION 3: RELATIONSHIPS LIST & INTEGRITY MATRIX
    # ---------------------------------------------------------
    add_heading_with_spacing(
        doc, "3. Entity Relationships & Foreign Key Integrity Matrix", level=1
    )

    p_rel = doc.add_paragraph(
        "The hotel_portal schema enforces referential integrity across 11 core relationships using explicit foreign "
        "keys with tailored deletion behaviors (CASCADE, RESTRICT, SET NULL) and corresponding SQLAlchemy ORM back_populates bindings."
    )
    p_rel.paragraph_format.space_after = Pt(8)

    rel_matrix = [
        (
            "users M:N roles",
            "user_roles (user_id -> users.id, role_id -> roles.id)",
            "ON DELETE CASCADE",
            "User.roles <-> Role.users",
            "Allows arbitrary assignment of security roles to users. Deleting a user or role cascades junction removal.",
        ),
        (
            "roles M:N permissions",
            "role_permissions (role_id -> roles.id, permission_id -> permissions.id)",
            "ON DELETE CASCADE",
            "Role.permissions <-> Permission.roles",
            "Maps functional authorizations to roles. Junction records cascade delete when role or permission is removed.",
        ),
        (
            "users 1:1 guests",
            "guests.user_id -> users.id (UNIQUE)",
            "ON DELETE RESTRICT",
            "User.guest <-> Guest.user",
            "Strict one-to-one guest customer profile per registered user. RESTRICT prevents deleting users with active guest accounts.",
        ),
        (
            "guests 1:N reservations",
            "reservations.guest_id -> guests.id",
            "ON DELETE RESTRICT",
            "Guest.reservations <-> Reservation.guest",
            "A guest can hold multiple bookings over time. Guests cannot be deleted while historical reservations exist.",
        ),
        (
            "rooms 1:N reservations",
            "reservations.room_id -> rooms.id",
            "ON DELETE RESTRICT",
            "Room.reservations <-> Reservation.room",
            "Rooms host multiple sequential reservations. Physical rooms cannot be dropped while reservations reference them.",
        ),
        (
            "room_types 1:N rooms",
            "rooms.room_type_id -> room_types.id",
            "ON DELETE RESTRICT",
            "RoomType.rooms <-> Room.room_type",
            "A room classification categorizes many physical rooms. Cannot delete room type while assigned rooms exist.",
        ),
        (
            "reservations 1:N service_requests",
            "service_requests.reservation_id -> reservations.id",
            "ON DELETE RESTRICT",
            "Reservation.service_requests <-> ServiceRequest.reservation",
            "Guests request services during an active stay. Reservations cannot be deleted while service requests exist.",
        ),
        (
            "service_categories 1:N service_requests",
            "service_requests.category_id -> service_categories.id",
            "ON DELETE RESTRICT",
            "ServiceCategory.service_requests <-> ServiceRequest.category",
            "Categories organize service tickets. Deletion of category blocked if existing tickets reference it.",
        ),
        (
            "users 1:N service_requests",
            "service_requests.assigned_to -> users.id",
            "ON DELETE SET NULL",
            "User.assigned_service_requests <-> ServiceRequest.assigned_staff",
            "Assigns staff members to tickets. If staff account is deleted, foreign key safely resets to NULL to preserve ticket history.",
        ),
        (
            "users 1:N reservations",
            "reservations.created_by -> users.id",
            "ON DELETE RESTRICT",
            "User.created_reservations <-> Reservation.creator",
            "Tracks identity of user who originated the reservation. Creator cannot be deleted if reservations exist.",
        ),
        (
            "users 1:N audit_logs",
            "audit_logs.user_id -> users.id",
            "ON DELETE SET NULL",
            "User.audit_logs <-> AuditLog.user",
            "Links mutations to user accounts. If user is purged, audit ledger entry is retained with NULL user_id for legal compliance.",
        ),
    ]

    r_widths = [1.2, 1.5, 1.1, 1.4, 1.7]
    tbl_r = doc.add_table(rows=1 + len(rel_matrix), cols=5)
    tbl_r.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_r = tbl_r.rows[0].cells
    hdr_r[0].paragraphs[0].text = "Relationship"
    hdr_r[1].paragraphs[0].text = "Foreign Key Path"
    hdr_r[2].paragraphs[0].text = "On Delete"
    hdr_r[3].paragraphs[0].text = "ORM back_populates"
    hdr_r[4].paragraphs[0].text = "Business Rationale & Rule"
    style_table_header(tbl_r.rows[0], r_widths)

    for idx, r_row in enumerate(rel_matrix):
        c_row = tbl_r.rows[idx + 1].cells
        for col_i in range(5):
            c_row[col_i].paragraphs[0].text = r_row[col_i]
        style_table_data(
            tbl_r.rows[idx + 1], is_even=(idx % 2 == 1), col_widths=r_widths
        )

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # ---------------------------------------------------------
    # SECTION 4: NORMALIZATION ANALYSIS (1NF to 3NF)
    # ---------------------------------------------------------
    add_heading_with_spacing(
        doc, "4. Database Normalization Analysis (1NF to 3NF)", level=1
    )

    p_norm_intro = doc.add_paragraph(
        "Database normalization is a systematic formal design technique aimed at eliminating data redundancy, "
        "preventing update, insertion, and deletion anomalies, and enforcing referential integrity. The hotel_portal "
        "schema strictly satisfies the requirements of Third Normal Form (3NF). Below is a step-by-step mathematical "
        "and architectural breakdown from First Normal Form (1NF) through Third Normal Form (3NF)."
    )
    p_norm_intro.paragraph_format.space_after = Pt(10)

    # 1NF
    add_heading_with_spacing(
        doc, "4.1 First Normal Form (1NF): Atomicity & Key Identification", level=2
    )
    p_1nf = doc.add_paragraph(
        "A relation is in First Normal Form (1NF) if and only if:\n"
        "1. Every attribute contains only atomic (indivisible) scalar values with no repeating groups or arrays.\n"
        "2. All occurrences of a row in any relation are uniquely identifiable via a designated primary key.\n"
        "3. Each attribute column has a unique identifier name and a uniform data domain.\n\n"
        "Compliance in hotel_portal:\n"
        "• Elimination of Multi-Valued Attributes: In early legacy designs, multiple roles or permissions might be "
        "stored as comma-delimited strings within a single cell (e.g., roles: 'guest,receptionist'). In hotel_portal, "
        "this is decomposed into independent relation tuples in junction tables user_roles and role_permissions.\n"
        "• Atomic Guest Names: Rather than storing a composite 'full_name' field, the guests entity decomposes identity into "
        "distinct first_name and last_name columns.\n"
        "• Primary Keys: Every table features an explicit primary key. Tables 1-3 and 6-12 utilize surrogate auto-incrementing "
        "integer identifiers (INT UNSIGNED or BIGINT UNSIGNED), while association tables 4 and 5 utilize composite primary "
        "keys (user_id, role_id) and (role_id, permission_id), guaranteeing complete tuple uniqueness across the schema."
    )
    p_1nf.paragraph_format.space_after = Pt(8)

    # 2NF
    add_heading_with_spacing(
        doc, "4.2 Second Normal Form (2NF): Full Functional Dependency", level=2
    )
    p_2nf = doc.add_paragraph(
        "A relation is in Second Normal Form (2NF) if and only if:\n"
        "1. It is already compliant with First Normal Form (1NF).\n"
        "2. Every non-prime attribute is fully functionally dependent on the entire primary key, rather than on a partial subset.\n\n"
        "Compliance in hotel_portal:\n"
        "• Second Normal Form is primarily relevant for relations possessing composite primary keys. The schema contains two "
        "tables with composite primary keys: user_roles (user_id, role_id) and role_permissions (role_id, permission_id).\n"
        "• In both junction tables, there are zero extraneous non-key attributes; the relations consist purely of prime key attributes. "
        "Consequently, partial key dependency is mathematically impossible, satisfying 2NF trivially.\n"
        "• In all remaining single-column primary key tables (users, guests, rooms, reservations, etc.), every non-key attribute "
        "(e.g., email, nightly_rate, check_in) depends strictly and entirely on the single surrogate primary key (id), thereby "
        "completely avoiding partial dependency."
    )
    p_2nf.paragraph_format.space_after = Pt(8)

    # 3NF
    add_heading_with_spacing(
        doc,
        "4.3 Third Normal Form (3NF): Elimination of Transitive Dependencies",
        level=2,
    )
    p_3nf = doc.add_paragraph(
        "A relation is in Third Normal Form (3NF) if and only if:\n"
        "1. It is already compliant with Second Normal Form (2NF).\n"
        "2. No non-prime attribute is transitively dependent on the primary key (i.e. whenever a functional dependency "
        "X -> Y holds, either X is a superkey, or Y is a prime attribute).\n\n"
        "Compliance in hotel_portal:\n"
        "• Separation of Guest Profiles from Users: Instead of storing guest address, first name, and phone directly in the users "
        "table—which would introduce transitive dependencies between account credentials and personal demographic details—a separate "
        "guests table is maintained in a 1:1 relationship with users.\n"
        "• Room Type Decoupling: In rooms, the nightly rate and maximum guest capacity are not stored locally. If stored directly "
        "in rooms, the dependency room_id -> room_type -> nightly_rate would constitute a classic transitive dependency, leading to "
        "update anomalies when room pricing changes. Instead, rooms references room_types via foreign key room_type_id, and room attributes "
        "(capacity, nightly_rate) depend solely on room_types.id.\n"
        "• Service Request Classification: In service_requests, category names (e.g. housekeeping, laundry) are factored out into "
        "the service_categories lookup table. Storing category names directly would create redundancy and transitive relationships.\n"
        "• Clean Reservations Architecture: In reservations, guest contact details and room features are not duplicated; only foreign "
        "keys guest_id and room_id are retained."
    )
    p_3nf.paragraph_format.space_after = Pt(8)

    # 4.4 Intentional Design Decisions
    add_heading_with_spacing(
        doc, "4.4 Strategic Design Justifications & Historical Integrity", level=2
    )
    p_strat = doc.add_paragraph(
        "Enterprise hotel systems operate under regulatory, legal, and operational constraints that require nuanced architectural "
        "decisions that harmonize 3NF rigor with transactional integrity:\n\n"
        "1. Snapshot Pricing via 'rate_at_booking' in reservations:\n"
        "A naive interpretation of normalization might suggest fetching room price at query time by joining room_types through rooms. "
        "However, hotel room rates fluctuate dynamically across seasons and promotional periods. Mutating room_types.nightly_rate in the "
        "future must never alter the historical billing amount of a previously booked stay. Storing rate_at_booking directly inside "
        "reservations represents a temporally point-in-time invariant snapshot rather than a transitive dependency, guaranteeing absolute "
        "financial audit integrity.\n\n"
        "2. Dynamic Calculation of Room Availability:\n"
        "The schema deliberately omits an 'is_available' boolean on the rooms table. Availability is a time-dependent, multi-interval property "
        "rather than an inherent static state of the physical room. Storing an availability flag would create severe update anomalies, race "
        "conditions, and data synchronization hazards during concurrent bookings. Instead, availability is computed dynamically by testing "
        "for overlapping date ranges against reservations where status NOT IN ('Cancelled'), accelerated by the composite B-tree index on "
        "(room_id, check_in, check_out).\n\n"
        "3. Append-Only Audit Logging with JSON Snapshots:\n"
        "The audit_logs table maintains a write-once, append-only history of critical mutations across all entities. By serializing "
        "old_values and new_values into MySQL 8 native JSON datatypes and indexing entity_name, entity_id, user_id, and created_at, "
        "the architecture achieves comprehensive non-repudiation, compliance, and disaster forensic capability without polluting operational "
        "entity schemas."
    )
    p_strat.paragraph_format.space_after = Pt(12)

    # Save document
    doc.save(DOCX_PATH)
    print(f"Documentation saved successfully to {DOCX_PATH}")


if __name__ == "__main__":
    build_schema_documentation()
