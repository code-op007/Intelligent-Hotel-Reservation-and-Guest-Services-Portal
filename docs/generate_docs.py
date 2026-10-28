"""Generate hotel_portal schema documentation and ER diagrams.

Figure 1: High-level Overview ERD (PNG at 300 DPI + SVG)
Figure 2: Detailed Entity-Relationship Diagram (PNG at 300 DPI + SVG)
Word Document: schema_documentation.docx with calm pastel styling, landscape diagram pages,
re-written normalization in plain English, Access Control & Audit section, and Next Phase Business Rules.
"""

import os  # noqa: I001
import subprocess
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

DOCS_DIR = (
    "/Users/gabriel/Documents/IntelligentHotelReservationAndGuestServicePortal/docs"
)
ROOT_DIR = "/Users/gabriel/Documents/IntelligentHotelReservationAndGuestServicePortal"
DOCX_PATH = os.path.join(ROOT_DIR, "schema_documentation.docx")

FIG1_DOT = os.path.join(DOCS_DIR, "figure1_overview.dot")
FIG1_PNG = os.path.join(DOCS_DIR, "figure1_overview.png")
FIG1_SVG = os.path.join(DOCS_DIR, "figure1_overview.svg")

FIG2A_DOT = os.path.join(DOCS_DIR, "figure2a_access_audit.dot")
FIG2A_PNG = os.path.join(DOCS_DIR, "figure2a_access_audit.png")
FIG2A_SVG = os.path.join(DOCS_DIR, "figure2a_access_audit.svg")

FIG2B_DOT = os.path.join(DOCS_DIR, "figure2b_operations.dot")
FIG2B_PNG = os.path.join(DOCS_DIR, "figure2b_operations.png")
FIG2B_SVG = os.path.join(DOCS_DIR, "figure2b_operations.svg")

FIG2_DOT = os.path.join(DOCS_DIR, "figure2_detailed.dot")
FIG2_PNG = os.path.join(DOCS_DIR, "figure2_detailed.png")
FIG2_SVG = os.path.join(DOCS_DIR, "figure2_detailed.svg")


# -------------------------------------------------------------
# 1. GRAPHVIZ DIAGRAM DEFINITIONS
# -------------------------------------------------------------


def build_figure1_dot():
    return """digraph HotelPortalOverview {
    graph [
        bgcolor="#FAFBFD",
        dpi=300,
        rankdir=TB,
        nodesep=0.7,
        ranksep=0.8,
        splines=spline,
        fontname="Helvetica Neue, Arial, sans-serif",
        compound=true,
        pad="0.5"
    ];
    node [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=9.5,
        shape=none,
        margin=0
    ];
    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8.5,
        fontcolor="#2F4A6B",
        color="#9AA8BA",
        penwidth=1.3
    ];

    // Access Control Zone
    subgraph cluster_access {
        label="  Access Control Zone  ";
        style="rounded,filled";
        fillcolor="#F4F8FD";
        color="#A9C7EE";
        fontcolor="#2F4A6B";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        roles [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="160"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>roles</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#5A6B82" POINT-SIZE="8">guest, reception_staff, administrator</FONT></TD></TR>
        </TABLE>>];

        permissions [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="130"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>permissions</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#5A6B82" POINT-SIZE="8">capability tokens</FONT></TD></TR>
        </TABLE>>];

        role_permissions [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED,DASHED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="22" WIDTH="130"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>role_permissions</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="18"><FONT COLOR="#5A6B82" POINT-SIZE="7"><I>«Junction M:N»</I></FONT></TD></TR>
        </TABLE>>];

        user_roles [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED,DASHED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="22" WIDTH="130"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>user_roles</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="18"><FONT COLOR="#5A6B82" POINT-SIZE="7"><I>«Junction M:N»</I></FONT></TD></TR>
        </TABLE>>];

        users [label=<<TABLE BORDER="2" CELLBORDER="0" CELLSPACING="0" COLOR="#2F4A6B" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="28" WIDTH="160"><FONT COLOR="#2F4A6B" POINT-SIZE="10"><B>users</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="24"><FONT COLOR="#2F4A6B" POINT-SIZE="8"><B>★ Central Auth Hub ★</B></FONT></TD></TR>
        </TABLE>>];

        permissions -> role_permissions [dir=both, arrowtail=teetee, arrowhead=crowodot, label="defines"];
        roles -> role_permissions [dir=both, arrowtail=teetee, arrowhead=crowodot, label="grant"];
        roles -> user_roles [dir=both, arrowtail=teetee, arrowhead=crowodot, label="includes"];
        users -> user_roles [dir=both, arrowtail=teetee, arrowhead=crowodot, label="has"];
    }

    // Rooms Zone
    subgraph cluster_rooms {
        label="  Rooms Zone  ";
        style="rounded,filled";
        fillcolor="#FDF7F2";
        color="#F7C9A5";
        fontcolor="#7A4A25";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        room_types [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F7C9A5" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F7C9A5" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="130"><FONT COLOR="#7A4A25" POINT-SIZE="9.5"><B>room_types</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#7A4A25" POINT-SIZE="8">Rates &amp; Capacity</FONT></TD></TR>
        </TABLE>>];

        rooms [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F7C9A5" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F7C9A5" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="130"><FONT COLOR="#7A4A25" POINT-SIZE="9.5"><B>rooms</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#7A4A25" POINT-SIZE="8">Physical Inventory</FONT></TD></TR>
        </TABLE>>];

        room_types -> rooms [dir=both, arrowtail=teetee, arrowhead=crowodot, label="classify"];
    }

    // Guests & Bookings Zone
    subgraph cluster_guests {
        labeljust=l;
        label="  Guests &amp; Bookings Zone  ";
        style="rounded,filled";
        fillcolor="#F4FAF6";
        color="#A8DCC0";
        fontcolor="#2F5B46";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        guests [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A8DCC0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A8DCC0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="130"><FONT COLOR="#2F5B46" POINT-SIZE="9.5"><B>guests</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#2F5B46" POINT-SIZE="8">1:1 Profile Details</FONT></TD></TR>
        </TABLE>>];

        reservations [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A8DCC0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A8DCC0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="150"><FONT COLOR="#2F5B46" POINT-SIZE="9.5"><B>reservations</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#2F5B46" POINT-SIZE="8">Stay Dates &amp; Snapshot</FONT></TD></TR>
        </TABLE>>];

        guests:s -> reservations:n [dir=both, arrowtail=teetee, arrowhead=crowodot, label="make"];
    }

    // Guest Services Zone
    subgraph cluster_services {
        label="  Guest Services Zone  ";
        style="rounded,filled";
        fillcolor="#F8F6FD";
        color="#CDBDF0";
        fontcolor="#4F3F7A";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        service_categories [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#CDBDF0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#CDBDF0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="130"><FONT COLOR="#4F3F7A" POINT-SIZE="9.5"><B>service_categories</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#4F3F7A" POINT-SIZE="8">Laundry, Cleaning, etc.</FONT></TD></TR>
        </TABLE>>];

        service_requests [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#CDBDF0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#CDBDF0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="130"><FONT COLOR="#4F3F7A" POINT-SIZE="9.5"><B>service_requests</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#4F3F7A" POINT-SIZE="8">Service Tickets</FONT></TD></TR>
        </TABLE>>];

        service_categories -> service_requests [dir=both, arrowtail=teetee, arrowhead=crowodot, label="classify"];
    }

    // Audit Trail Zone
    subgraph cluster_audit {
        label="  Audit Trail Zone  ";
        style="rounded,filled";
        fillcolor="#FDF5F6";
        color="#F2B5BE";
        fontcolor="#7A3A44";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        audit_logs [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F2B5BE" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F2B5BE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" WIDTH="150"><FONT COLOR="#7A3A44" POINT-SIZE="9.5"><B>audit_logs</B></FONT></TD></TR>
            <TR><TD ALIGN="CENTER" HEIGHT="22"><FONT COLOR="#7A3A44" POINT-SIZE="8"><B>«Append-Only Ledger»</B></FONT></TD></TR>
        </TABLE>>];
    }

    // Legend & Architecture Callouts Card
    subgraph cluster_callouts {
        label="  System Legend &amp; Architecture Notes  ";
        style="rounded,filled";
        fillcolor="#FFFFFF";
        color="#DDE4EE";
        fontcolor="#3B4558";
        fontsize=10;
        penwidth=1.0;
        margin=12;

        callouts_card [label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="3">
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>■ Access Control</B></FONT></TD>
                <TD ALIGN="LEFT"><FONT COLOR="#7A4A25" POINT-SIZE="8.5"><B>■ Rooms</B></FONT></TD>
                <TD ALIGN="LEFT"><FONT COLOR="#2F5B46" POINT-SIZE="8.5"><B>■ Guests &amp; Bookings</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#4F3F7A" POINT-SIZE="8.5"><B>■ Guest Services</B></FONT></TD>
                <TD ALIGN="LEFT"><FONT COLOR="#7A3A44" POINT-SIZE="8.5"><B>■ Audit Trail</B></FONT></TD>
                <TD ALIGN="LEFT"><FONT COLOR="#5A6B82" POINT-SIZE="8.5"><B>╌╌ Junction Table</B></FONT></TD></TR>
            <TR><TD COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="7.5"><B>Note:</B> audit_logs records changes to every table (entity_name + entity_id)</FONT></TD></TR>
            <TR><TD COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="7.5"><B>Crow&#39;s Foot:</B> || = Exactly One,  o| = Zero or One,  &gt;o = Zero or Many</FONT></TD></TR>
        </TABLE>>];
    }

    // Cross-cluster connections
    users:sw -> guests:e [dir=both, arrowtail=teetee, arrowhead=teeodot, label="own"];
    users:s -> reservations:nw [dir=both, arrowtail=teetee, arrowhead=crowodot, xlabel="create"];
    rooms:w -> reservations:e [dir=both, arrowtail=teetee, arrowhead=crowodot, label="are booked in"];
    users:w -> audit_logs:nw [dir=both, arrowtail=teeodot, arrowhead=crowodot, label="are recorded in"];
    
    users:e -> service_requests:se [dir=both, arrowtail=teeodot, arrowhead=crowodot, label="handle (assigned_to)", constraint=false];
    reservations:s -> service_requests:w [dir=both, arrowtail=teetee, arrowhead=crowodot, label="have"];

    user_roles -> users [style=invis, weight=5];
}
"""


def build_figure2a_dot():
    return """digraph HotelPortalAccessControlAudit {
    graph [
        bgcolor="#FAFBFD",
        dpi=300,
        rankdir=LR,
        nodesep=0.7,
        ranksep=0.8,
        splines=spline,
        fontname="Helvetica Neue, Arial, sans-serif",
        compound=true,
        pad="0.5"
    ];
    node [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=9,
        shape=none,
        margin=0
    ];
    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8.5,
        fontcolor="#2F4A6B",
        color="#9AA8BA",
        penwidth=1.3
    ];

    // Access Control Subgraph
    subgraph cluster_access {
        label="  Access Control Zone (RBAC)  ";
        style="rounded,filled";
        fillcolor="#F4F8FD";
        color="#A9C7EE";
        fontcolor="#2F4A6B";
        fontsize=11.5;
        penwidth=1.2;
        margin=16;

        permissions [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="10"><B>permissions</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#8E44AD" POINT-SIZE="7.5"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">code</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(100)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
        </TABLE>>];

        roles [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="10"><B>roles</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#8E44AD" POINT-SIZE="7.5"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
        </TABLE>>];

        role_permissions [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED,DASHED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>role_permissions</B> <FONT POINT-SIZE="7.5"><I>[M:N]</I></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">role_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">permission_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
        </TABLE>>];

        user_roles [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED,DASHED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>user_roles</B> <FONT POINT-SIZE="7.5"><I>[M:N]</I></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">user_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">role_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
        </TABLE>>];

        users [label=<<TABLE BORDER="2" CELLBORDER="0" CELLSPACING="0" COLOR="#2F4A6B" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="28" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="10.5"><B>users</B> <FONT POINT-SIZE="8.5"><B>★ Central Auth Hub ★</B></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#8E44AD" POINT-SIZE="7.5"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">username</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#8E44AD" POINT-SIZE="7.5"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">email</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(100)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#27AE60" POINT-SIZE="7.5"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">password_hash</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7.5"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">is_active</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">BOOLEAN (TRUE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">last_login_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7.5"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME (NOW)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#27AE60" POINT-SIZE="7.5"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
        </TABLE>>];

        permissions:e -> role_permissions:w [dir=both, arrowtail=teetee, arrowhead=crowodot, label="defines"];
        roles:e -> role_permissions:w [dir=both, arrowtail=teetee, arrowhead=crowodot, label="grant"];
        roles:e -> user_roles:w [dir=both, arrowtail=teetee, arrowhead=crowodot, label="includes"];
        users:w -> user_roles:e [dir=both, arrowtail=teetee, arrowhead=crowodot, label="has"];
    }

    // Right Side: Audit Trail Zone
    subgraph cluster_audit {
        label="  Audit Trail Zone  ";
        style="rounded,filled";
        fillcolor="#FDF5F6";
        color="#F2B5BE";
        fontcolor="#7A3A44";
        fontsize=11.5;
        penwidth=1.2;
        margin=16;

        audit_logs [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F2B5BE" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F2B5BE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="28" COLSPAN="3"><FONT COLOR="#7A3A44" POINT-SIZE="10.5"><B>audit_logs</B> <FONT POINT-SIZE="8"><B>[APPEND-ONLY]</B></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7.5"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">BIGINT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#2980B9" POINT-SIZE="7.5"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">user_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">INT UN (SET NULL)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7.5"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">action</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(30)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#27AE60" POINT-SIZE="7.5"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">entity_name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">entity_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">old_values</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">JSON</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">new_values</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">JSON</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">ip_address</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">VARCHAR(45)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7.5"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME (NOW)</FONT></TD></TR>
            <TR><TD BGCOLOR="#FCEDEF" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#7A3A44" POINT-SIZE="7"><I>INDEX (entity_name, entity_id); INDEX (user_id); INDEX (created_at)</I></FONT></TD></TR>
        </TABLE>>];
    }

    subgraph cluster_callouts {
        label="  Architecture Callouts: Access Control &amp; Audit Trail  ";
        style="rounded,filled";
        fillcolor="#FFFFFF";
        color="#DDE4EE";
        fontcolor="#3B4558";
        fontsize=11;
        penwidth=1.0;
        margin=16;

        callouts_card [label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="5">
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>1. Role-Based Access Control Architecture (RBAC):</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   Users map to Roles (M:N via user_roles); Roles map to Permissions (M:N via role_permissions).</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>2. Role Separation &amp; Least Privilege:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   • <B>guest</B>: view personal profile, view available rooms, book stays, submit service requests.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   • <B>reception_staff</B>: check-in guests, update reservations, assign staff to service tickets.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   • <B>administrator</B>: full system control, manage room rates, manage roles, audit inspection.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>3. Foreign Key ON DELETE Actions:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   • Junction tables (user_roles, role_permissions) use CASCADE.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   • audit_logs.user_id uses SET NULL: deleting an account preserves immutable audit logs.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>4. Append-Only Audit Trail Ledger:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   audit_logs is append-only (no updates/deletions). Stores before/after JSON states.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>5. Polymorphic Entity Scope:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8.5">   (entity_name + entity_id) records changes across any table without separate log tables.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9"><B>Crow&#39;s Foot Notation:</B> || = Exactly One,  o| = Zero or One,  &gt;o = Zero or Many</FONT></TD></TR>
        </TABLE>>];
    }

    // Cross connection
    users:e -> audit_logs:w [dir=both, arrowtail=teeodot, arrowhead=crowodot, label="are recorded in", minlen=2];
    callouts_card -> audit_logs [style=invis];
}
"""


def build_figure2b_dot():
    return """digraph HotelPortalOperations {
    graph [
        bgcolor="#FAFBFD",
        dpi=300,
        rankdir=TB,
        nodesep=0.75,
        ranksep=0.8,
        splines=spline,
        fontname="Helvetica Neue, Arial, sans-serif",
        compound=true,
        pad="0.5"
    ];
    node [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8.5,
        shape=none,
        margin=0
    ];
    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8,
        fontcolor="#2F4A6B",
        color="#9AA8BA",
        penwidth=1.3,
        labelfontname="Helvetica Neue, Arial, sans-serif",
        labelfontsize=8,
        labelfontcolor="#2F4A6B"
    ];

    // Left Column: User Context & Guest Services
    subgraph cluster_auth_ref {
        label="  Authentication Context  ";
        style="rounded,filled";
        fillcolor="#F4F8FD";
        color="#A9C7EE";
        fontcolor="#2F4A6B";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        users [label=<<TABLE BORDER="2" CELLBORDER="0" CELLSPACING="0" COLOR="#2F4A6B" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>users</B> <FONT POINT-SIZE="7.5"><B>★ Auth Hub ★</B></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">username</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">email</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(100)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">is_active</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">BOOLEAN (TRUE)</FONT></TD></TR>
            <TR><TD BGCOLOR="#EAF2FC" STYLE="ROUNDED" COLSPAN="3" ALIGN="CENTER" HEIGHT="18"><FONT COLOR="#2F4A6B" POINT-SIZE="7"><I>Partial view - full table in Figure 2A</I></FONT></TD></TR>
        </TABLE>>];
    }

    // Center Column: Guests & Bookings
    subgraph cluster_guests {
        labeljust=l;
        label="  Guests &amp; Bookings Zone  ";
        style="rounded,filled";
        fillcolor="#F4FAF6";
        color="#A8DCC0";
        fontcolor="#2F5B46";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        guests [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A8DCC0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A8DCC0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F5B46" POINT-SIZE="9.5"><B>guests</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK,UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">user_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">first_name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">last_name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">phone</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(20)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">address</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
        </TABLE>>];

        reservations [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A8DCC0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A8DCC0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F5B46" POINT-SIZE="9.5"><B>reservations</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">booking_reference</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(20)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">guest_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">room_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">check_in</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATE</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">check_out</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">DATE</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">rate_at_booking</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DECIMAL(10,2)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">status</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(20) [Pending]</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_by</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
            <TR><TD BGCOLOR="#EAF7F0" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#2F5B46" POINT-SIZE="6.5"><I>CHECK: check_out &gt; check_in; INDEX (room_id, check_in, check_out)</I></FONT></TD></TR>
        </TABLE>>];

        guests:s -> reservations:n [dir=both, arrowtail=teetee, arrowhead=crowodot, label="make"];
    }

    // Right Column: Rooms Inventory
    subgraph cluster_rooms {
        label="  Rooms Inventory Zone  ";
        style="rounded,filled";
        fillcolor="#FDF7F2";
        color="#F7C9A5";
        fontcolor="#7A4A25";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        room_types [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F7C9A5" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F7C9A5" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#7A4A25" POINT-SIZE="9.5"><B>room_types</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">capacity</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">TINYINT UN</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">nightly_rate</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DECIMAL(10,2)</FONT></TD></TR>
            <TR><TD BGCOLOR="#FDF1E7" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#7A4A25" POINT-SIZE="6.5"><I>CHECK: capacity &gt; 0, nightly_rate &gt;= 0</I></FONT></TD></TR>
        </TABLE>>];

        rooms [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F7C9A5" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F7C9A5" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#7A4A25" POINT-SIZE="9.5"><B>rooms</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">room_number</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">VARCHAR(10)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">floor</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">TINYINT</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">room_type_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">is_in_service</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">BOOLEAN (TRUE)</FONT></TD></TR>
            <TR><TD BGCOLOR="#FDF1E7" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#7A4A25" POINT-SIZE="6.5"><I>Availability calculated, not stored</I></FONT></TD></TR>
        </TABLE>>];

        room_types -> rooms [dir=both, arrowtail=teetee, arrowhead=crowodot, label="classify"];
    }

    // Bottom Column: Guest Services
    subgraph cluster_services {
        label="  Guest Services Zone  ";
        style="rounded,filled";
        fillcolor="#F8F6FD";
        color="#CDBDF0";
        fontcolor="#4F3F7A";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        service_categories [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#CDBDF0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#CDBDF0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#4F3F7A" POINT-SIZE="9.5"><B>service_categories</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
        </TABLE>>];

        service_requests [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#CDBDF0" BGCOLOR="#FFFFFF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#CDBDF0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#4F3F7A" POINT-SIZE="9.5"><B>service_requests</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">reservation_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">category_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">TEXT</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">assigned_to</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (SET NULL)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">status</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">VARCHAR(20) [Submitted]</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">completed_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD BGCOLOR="#F2EEFC" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#4F3F7A" POINT-SIZE="6.5"><I>CHECK: status IN (Submitted, Assigned, In Progress, Completed)</I></FONT></TD></TR>
        </TABLE>>];

        // classify connection specified with ports below
    }

    // Callouts & Rules Box
    subgraph cluster_callouts {
        label="  Architecture Callouts: Operations &amp; Bookings  ";
        style="rounded,filled";
        fillcolor="#FFFFFF";
        color="#DDE4EE";
        fontcolor="#3B4558";
        fontsize=10.5;
        penwidth=1.0;
        margin=14;

        callouts_card [label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="4">
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9"><B>1. Availability is calculated, not stored:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8">   Computed from active reservations with status IN (Pending,Confirmed,Checked-in).</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9"><B>2. rate_at_booking keeps booking-date price:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8">   Historical price snapshot locked at booking; future room_type rate changes do not affect it.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9"><B>3. Overlap rule:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8">   new_check_in &lt; existing_check_out AND new_check_out &gt; existing_check_in</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="9"><B>4. ON DELETE Foreign Key Rules:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="8">   CASCADE = delete linked row; RESTRICT = prevent deletion; SET NULL = keep row and clear FK.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>Crow&#39;s Foot Notation:</B> || = Exactly One,  o| = Zero or One,  &gt;o = Zero or Many</FONT></TD></TR>
        </TABLE>>];
    }

    // Connections:
    users:sw -> guests:e [dir=both, arrowtail=teetee, arrowhead=teeodot, label="own"];
    users:s -> reservations:nw [dir=both, arrowtail=teetee, arrowhead=crowodot, xlabel="create"];
    rooms:w -> reservations:e [dir=both, arrowtail=teetee, arrowhead=crowodot, label="are booked in"];
    
    reservations:se -> service_requests:nw [dir=both, arrowtail=teetee, arrowhead=crowodot, label="have"];
    service_categories:s -> service_requests:ne [dir=both, arrowtail=teetee, arrowhead=crowodot, label="classify"];
    users:e -> service_requests:e [dir=both, arrowtail=teeodot, arrowhead=crowodot, headlabel="handle (assigned_to)  ", labeldistance=4.5, labelangle=35, constraint=false];
}
"""


def build_figure2_dot():
    return """digraph HotelPortalDetailed {
    graph [
        bgcolor="#FAFBFD",
        dpi=300,
        rankdir=TB,
        nodesep=0.6,
        ranksep=0.75,
        splines=spline,
        fontname="Helvetica Neue, Arial, sans-serif",
        compound=true,
        pad="0.4"
    ];
    node [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8.5,
        shape=none,
        margin=0
    ];
    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8,
        fontcolor="#2F4A6B",
        color="#9AA8BA",
        penwidth=1.3,
        labelfontname="Helvetica Neue, Arial, sans-serif",
        labelfontsize=8,
        labelfontcolor="#2F4A6B"
    ];

    // Access Control (Left/Top)
    subgraph cluster_access {
        label="  Access Control Zone  ";
        style="rounded,filled";
        fillcolor="#F4F8FD";
        color="#A9C7EE";
        fontcolor="#2F4A6B";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        roles [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>roles</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
        </TABLE>>];

        permissions [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="9.5"><B>permissions</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">code</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(100)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
        </TABLE>>];

        role_permissions [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED,DASHED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="22" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="9"><B>role_permissions</B> <FONT POINT-SIZE="7"><I>[M:N]</I></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">role_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">permission_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
        </TABLE>>];

        user_roles [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A9C7EE" BGCOLOR="#EAF2FC" STYLE="ROUNDED,DASHED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="22" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="9"><B>user_roles</B> <FONT POINT-SIZE="7"><I>[M:N]</I></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">user_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK,FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">role_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">INT UN (CASCADE)</FONT></TD></TR>
        </TABLE>>];

        users [label=<<TABLE BORDER="2" CELLBORDER="0" CELLSPACING="0" COLOR="#2F4A6B" BGCOLOR="#EAF2FC" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A9C7EE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="26" COLSPAN="3"><FONT COLOR="#2F4A6B" POINT-SIZE="10"><B>users</B> <FONT POINT-SIZE="8"><B>★ Central Hub ★</B></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">username</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">email</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(100)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">password_hash</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">is_active</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">BOOLEAN (TRUE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">last_login_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME (NOW)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FAFD"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FAFD"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
        </TABLE>>];

        permissions -> role_permissions [dir=both, arrowtail=teetee, arrowhead=crowodot, label="defines"];
        roles -> role_permissions [dir=both, arrowtail=teetee, arrowhead=crowodot, label="grant"];
        roles -> user_roles [dir=both, arrowtail=teetee, arrowhead=crowodot, label="includes"];
        users -> user_roles [dir=both, arrowtail=teetee, arrowhead=crowodot, label="has"];
    }

    // Rooms (Top-Right)
    subgraph cluster_rooms {
        label="  Rooms Zone  ";
        style="rounded,filled";
        fillcolor="#FDF7F2";
        color="#F7C9A5";
        fontcolor="#7A4A25";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        room_types [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F7C9A5" BGCOLOR="#FDF1E7" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F7C9A5" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#7A4A25" POINT-SIZE="9.5"><B>room_types</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">capacity</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">TINYINT UN</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">nightly_rate</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DECIMAL(10,2)</FONT></TD></TR>
            <TR><TD BGCOLOR="#FDF1E7" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#7A4A25" POINT-SIZE="6.5"><I>CHECK: capacity &gt; 0, nightly_rate &gt;= 0</I></FONT></TD></TR>
        </TABLE>>];

        rooms [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F7C9A5" BGCOLOR="#FDF1E7" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F7C9A5" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#7A4A25" POINT-SIZE="9.5"><B>rooms</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">room_number</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">VARCHAR(10)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">floor</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">TINYINT</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDFBF9"><FONT COLOR="#3B4558">room_type_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDFBF9"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">is_in_service</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">BOOLEAN (TRUE)</FONT></TD></TR>
            <TR><TD BGCOLOR="#FDF1E7" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#7A4A25" POINT-SIZE="6.5"><I>Availability calculated, not stored</I></FONT></TD></TR>
        </TABLE>>];

        room_types -> rooms [dir=both, arrowtail=teetee, arrowhead=crowodot, label="classify"];
    }

    // Guests & Bookings (Center-Right)
    subgraph cluster_guests {
        labeljust=l;
        label="  Guests &amp; Bookings Zone  ";
        style="rounded,filled";
        fillcolor="#F4FAF6";
        color="#A8DCC0";
        fontcolor="#2F5B46";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        guests [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A8DCC0" BGCOLOR="#EAF7F0" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A8DCC0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F5B46" POINT-SIZE="9.5"><B>guests</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK,UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">user_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">first_name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">last_name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">phone</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(20)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">address</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(255)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
        </TABLE>>];

        reservations [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#A8DCC0" BGCOLOR="#EAF7F0" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#A8DCC0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#2F5B46" POINT-SIZE="9.5"><B>reservations</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">booking_reference</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(20)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">guest_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">room_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">check_in</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATE</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">check_out</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">DATE</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">rate_at_booking</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DECIMAL(10,2)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">status</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">VARCHAR(20) [Pending]</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_by</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#F8FCFA"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#F8FCFA"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
            <TR><TD BGCOLOR="#EAF7F0" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#2F5B46" POINT-SIZE="6.5"><I>CHECK: check_out &gt; check_in; INDEX (room_id, check_in, check_out)</I></FONT></TD></TR>
        </TABLE>>];

        guests:s -> reservations:n [dir=both, arrowtail=teetee, arrowhead=crowodot, label="make"];
    }

    // Guest Services (Bottom-Right)
    subgraph cluster_services {
        label="  Guest Services Zone  ";
        style="rounded,filled";
        fillcolor="#F8F6FD";
        color="#CDBDF0";
        fontcolor="#4F3F7A";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        service_categories [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#CDBDF0" BGCOLOR="#F2EEFC" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#CDBDF0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#4F3F7A" POINT-SIZE="9.5"><B>service_categories</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#8E44AD" POINT-SIZE="7"><B>[UQ]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
        </TABLE>>];

        service_requests [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#CDBDF0" BGCOLOR="#F2EEFC" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#CDBDF0" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#4F3F7A" POINT-SIZE="9.5"><B>service_requests</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">reservation_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">category_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (RESTRICT)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">description</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">TEXT</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">assigned_to</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UN (SET NULL)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">status</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">VARCHAR(20) [Submitted]</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FBF9FE"><FONT COLOR="#3B4558">updated_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FBF9FE"><FONT COLOR="#8A94A6">DATETIME (ON UPDATE)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">completed_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME</FONT></TD></TR>
            <TR><TD BGCOLOR="#F2EEFC" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#4F3F7A" POINT-SIZE="6.5"><I>CHECK: status IN (Submitted, Assigned, In Progress, Completed)</I></FONT></TD></TR>
        </TABLE>>];

        // classify connection specified with ports below
    }

    // Audit Trail (Middle-Right)
    subgraph cluster_audit {
        label="  Audit Trail Zone  ";
        style="rounded,filled";
        fillcolor="#FDF5F6";
        color="#F2B5BE";
        fontcolor="#7A3A44";
        fontsize=11;
        penwidth=1.2;
        margin=14;

        audit_logs [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#F2B5BE" BGCOLOR="#FCEDEF" STYLE="ROUNDED">
            <TR><TD BGCOLOR="#F2B5BE" STYLE="ROUNDED" ALIGN="CENTER" HEIGHT="24" COLSPAN="3"><FONT COLOR="#7A3A44" POINT-SIZE="9.5"><B>audit_logs</B> <FONT POINT-SIZE="7"><B>[APPEND-ONLY]</B></FONT></FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#C0392B" POINT-SIZE="7"><B>[PK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558"><B>id</B></FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">BIGINT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#2980B9" POINT-SIZE="7"><B>[FK]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">user_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">INT UN (SET NULL)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">action</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">VARCHAR(30)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">entity_name</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">VARCHAR(50)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">entity_id</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">INT UNSIGNED</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">old_values</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">JSON</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">new_values</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">JSON</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"></TD><TD ALIGN="LEFT" BGCOLOR="#FDF8F9"><FONT COLOR="#3B4558">ip_address</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FDF8F9"><FONT COLOR="#8A94A6">VARCHAR(45)</FONT></TD></TR>
            <TR><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#27AE60" POINT-SIZE="7"><B>[NN]</B></FONT></TD><TD ALIGN="LEFT" BGCOLOR="#FFFFFF"><FONT COLOR="#3B4558">created_at</FONT></TD><TD ALIGN="RIGHT" BGCOLOR="#FFFFFF"><FONT COLOR="#8A94A6">DATETIME (NOW)</FONT></TD></TR>
            <TR><TD BGCOLOR="#FCEDEF" COLSPAN="3" ALIGN="LEFT"><FONT COLOR="#7A3A44" POINT-SIZE="6.5"><I>INDEX (entity_name, entity_id); INDEX (user_id); INDEX (created_at)</I></FONT></TD></TR>
        </TABLE>>];
    }

    // Callout Boxes & Legend (Top-Right)
    subgraph cluster_callouts {
        label="  Architecture Callouts &amp; Rules  ";
        style="rounded,filled";
        fillcolor="#FFFFFF";
        color="#DDE4EE";
        fontcolor="#3B4558";
        fontsize=10.5;
        penwidth=1.0;
        margin=12;

        callouts_card [label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="3">
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>1. Availability is calculated, not stored:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="7.5">   Computed dynamically from reservations with status IN (Pending,Confirmed,Checked-in).</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>2. rate_at_booking keeps booking-date price:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="7.5">   Historical price snapshot locked at booking; future room_type rate changes do not affect it.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>3. Overlap rule:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="7.5">   new_check_in &lt; existing_check_out AND new_check_out &gt; existing_check_in</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>4. ON DELETE meaning:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="7.5">   CASCADE = delete linked row; RESTRICT = prevent deletion; SET NULL = keep row and clear FK.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8.5"><B>5. audit_logs is append-only:</B></FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#555555" POINT-SIZE="7.5">   Records are never edited or deleted; maintains full history of entity mutations.</FONT></TD></TR>
            <TR><TD ALIGN="LEFT"><FONT COLOR="#2F4A6B" POINT-SIZE="8"><B>Crow&#39;s Foot Notation:</B> || = Exactly One,  o| = Zero or One,  &gt;o = Zero or Many</FONT></TD></TR>
        </TABLE>>];
    }

    // Cross-cluster connections
    users:sw -> guests:e [dir=both, arrowtail=teetee, arrowhead=teeodot, label="own"];
    users:s -> reservations:nw [dir=both, arrowtail=teetee, arrowhead=crowodot, xlabel="create"];
    users:w -> audit_logs:nw [dir=both, arrowtail=teeodot, arrowhead=crowodot, label="are recorded in"];
    
    rooms:w -> reservations:e [dir=both, arrowtail=teetee, arrowhead=crowodot, label="are booked in"];
    reservations:se -> service_requests:nw [dir=both, arrowtail=teetee, arrowhead=crowodot, label="have"];
    service_categories:s -> service_requests:ne [dir=both, arrowtail=teetee, arrowhead=crowodot, label="classify"];
    users:e -> service_requests:e [dir=both, arrowtail=teeodot, arrowhead=crowodot, headlabel="handle (assigned_to)  ", labeldistance=4.5, labelangle=35, constraint=false];

    user_roles -> users [style=invis, weight=5];
}
"""


def render_diagrams():
    os.makedirs(DOCS_DIR, exist_ok=True)

    with open(FIG1_DOT, "w") as f:
        f.write(build_figure1_dot())

    with open(FIG2A_DOT, "w") as f:
        f.write(build_figure2a_dot())

    with open(FIG2B_DOT, "w") as f:
        f.write(build_figure2b_dot())

    with open(FIG2_DOT, "w") as f:
        f.write(build_figure2_dot())

    # Compile Figure 1 (300 DPI PNG + SVG)
    subprocess.run(["dot", "-Tpng", "-Gdpi=300", FIG1_DOT, "-o", FIG1_PNG], check=True)
    subprocess.run(["dot", "-Tsvg", FIG1_DOT, "-o", FIG1_SVG], check=True)
    print("Figure 1 generated:", FIG1_PNG, FIG1_SVG)

    # Compile Figure 2A (300 DPI PNG + SVG)
    subprocess.run(["dot", "-Tpng", "-Gdpi=300", FIG2A_DOT, "-o", FIG2A_PNG], check=True)
    subprocess.run(["dot", "-Tsvg", FIG2A_DOT, "-o", FIG2A_SVG], check=True)
    print("Figure 2A generated:", FIG2A_PNG, FIG2A_SVG)

    # Compile Figure 2B (300 DPI PNG + SVG)
    subprocess.run(["dot", "-Tpng", "-Gdpi=300", FIG2B_DOT, "-o", FIG2B_PNG], check=True)
    subprocess.run(["dot", "-Tsvg", FIG2B_DOT, "-o", FIG2B_SVG], check=True)
    print("Figure 2B generated:", FIG2B_PNG, FIG2B_SVG)

    # Compile Figure 2 Detailed (300 DPI PNG + SVG)
    subprocess.run(["dot", "-Tpng", "-Gdpi=300", FIG2_DOT, "-o", FIG2_PNG], check=True)
    subprocess.run(["dot", "-Tsvg", FIG2_DOT, "-o", FIG2_SVG], check=True)
    print("Figure 2 Detailed generated:", FIG2_PNG, FIG2_SVG)


# -------------------------------------------------------------
# 2. WORD DOCUMENT GENERATION WITH PYTHON-DOCX
# -------------------------------------------------------------


def set_cell_background(cell, hex_color):
    tcPr = cell._element.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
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


def set_cell_border(cell, color="E3E8F0", sz="4", val="single"):
    tcPr = cell._element.get_or_add_tcPr()
    borders = parse_xml(
        f"<w:tcBorders {nsdecls('w')}>\n"
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)


def style_table_header(row, col_widths=None):
    for idx, cell in enumerate(row.cells):
        set_cell_background(cell, "EAF2FC")
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        set_cell_border(cell, color="DDE4EE")
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(47, 74, 107)  # #2F4A6B
                run.font.name = "Calibri"
                run.font.size = Pt(9.5)
        if col_widths and idx < len(col_widths):
            cell.width = Inches(col_widths[idx])


def style_table_data(row, is_even=False, col_widths=None):
    bg_color = "F8FAFD" if is_even else "FFFFFF"
    for idx, cell in enumerate(row.cells):
        set_cell_background(cell, bg_color)
        set_cell_margins(cell, top=70, bottom=70, left=110, right=110)
        set_cell_border(cell, color="E3E8F0")
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(59, 69, 88)  # #3B4558
        if col_widths and idx < len(col_widths):
            cell.width = Inches(col_widths[idx])


def add_heading(doc, text, level):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.line_spacing = 1.15
    for r in h.runs:
        r.font.name = "Calibri"
        if level == 1:
            r.font.color.rgb = RGBColor(47, 74, 107)  # #2F4A6B
            r.font.size = Pt(15)
            r.font.bold = True
        elif level == 2:
            r.font.color.rgb = RGBColor(59, 69, 88)  # #3B4558
            r.font.size = Pt(12.5)
            r.font.bold = True
        elif level == 3:
            r.font.color.rgb = RGBColor(90, 107, 130)
            r.font.size = Pt(10.5)
            r.font.bold = True
    return h


def add_p(doc, text, space_after=6, italic=False, muted=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.italic = italic
    if muted:
        r.font.color.rgb = RGBColor(138, 148, 166)  # #8A94A6
    else:
        r.font.color.rgb = RGBColor(59, 69, 88)  # #3B4558
    return p


def add_callout(
    doc, title, text, bar_color="A9C7EE", bg_color="F4F8FD", text_color="2F4A6B"
):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=90, bottom=90, left=140, right=140)

    tcPr = cell._element.get_or_add_tcPr()
    tcBorders = parse_xml(
        f"<w:tcBorders {nsdecls('w')}>\n"
        f'  <w:left w:val="single" w:sz="18" w:space="0" w:color="{bar_color}"/>\n'
        f'  <w:top w:val="none"/>\n'
        f'  <w:right w:val="none"/>\n'
        f'  <w:bottom w:val="none"/>\n'
        f"</w:tcBorders>"
    )
    tcPr.append(tcBorders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15

    r1 = p.add_run(f"{title} ")
    r1.font.bold = True
    r1.font.name = "Calibri"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = RGBColor(
        int(text_color[:2], 16), int(text_color[2:4], 16), int(text_color[4:], 16)
    )

    r2 = p.add_run(text)
    r2.font.name = "Calibri"
    r2.font.size = Pt(9)
    r2.font.color.rgb = RGBColor(59, 69, 88)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(2)
    p_after.paragraph_format.space_after = Pt(4)


def setup_page_numbers_in_footer(doc):
    for s_idx, section in enumerate(doc.sections):
        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_after = Pt(0)

        # Muted grey text
        r = p.add_run("Hotel Portal Schema Documentation | Page ")
        r.font.name = "Calibri"
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(138, 148, 166)

        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        r._r.append(fld)

        r2 = p.add_run(" of ")
        r2.font.name = "Calibri"
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = RGBColor(138, 148, 166)

        fld2 = OxmlElement("w:fldSimple")
        fld2.set(qn("w:instr"), "NUMPAGES")
        r2._r.append(fld2)


def generate_documentation_docx():
    doc = Document()

    # Section 0: Title & Overview (Portrait)
    s0 = doc.sections[0]
    s0.orientation = WD_ORIENT.PORTRAIT
    s0.page_width = Inches(8.5)
    s0.page_height = Inches(11.0)
    s0.top_margin = Inches(0.8)
    s0.bottom_margin = Inches(0.8)
    s0.left_margin = Inches(0.8)
    s0.right_margin = Inches(0.8)

    # Title Card Table
    title_tbl = doc.add_table(rows=1, cols=1)
    title_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_title = title_tbl.cell(0, 0)
    set_cell_background(c_title, "EAF2FC")
    set_cell_margins(c_title, top=140, bottom=140, left=180, right=180)
    set_cell_border(c_title, color="A9C7EE", sz="12")

    p_t = c_title.paragraphs[0]
    p_t.paragraph_format.space_after = Pt(2)
    r_t = p_t.add_run("Hotel Portal Database")
    r_t.font.name = "Calibri"
    r_t.font.size = Pt(22)
    r_t.font.bold = True
    r_t.font.color.rgb = RGBColor(47, 74, 107)  # #2F4A6B

    p_st = c_title.add_paragraph()
    p_st.paragraph_format.space_after = Pt(0)
    r_st = p_st.add_run(
        "Schema Architecture, ER Diagrams, Data Dictionary, and Next-Phase Business Rules"
    )
    r_st.font.name = "Calibri"
    r_st.font.size = Pt(11)
    r_st.font.color.rgb = RGBColor(90, 107, 130)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # Metadata bar
    meta_tbl = doc.add_table(rows=1, cols=4)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_items = [
        ("Database:", "hotel_portal"),
        ("Engine / Charset:", "MySQL 8 / InnoDB / utf8mb4"),
        ("ORM / Tooling:", "SQLAlchemy 2.0 / Alembic"),
        ("Date / Version:", "October 2026 / Phase 1"),
    ]
    for i, (k, v) in enumerate(meta_items):
        cell = meta_tbl.cell(0, i)
        set_cell_background(cell, "F8FAFD")
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        set_cell_border(cell, color="E3E8F0")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rk = p.add_run(f"{k}\n")
        rk.font.name = "Calibri"
        rk.font.size = Pt(8)
        rk.font.bold = True
        rk.font.color.rgb = RGBColor(47, 74, 107)
        rv = p.add_run(v)
        rv.font.name = "Calibri"
        rv.font.size = Pt(8)
        rv.font.color.rgb = RGBColor(90, 107, 130)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_heading(doc, "1. Executive Summary & Architecture Overview", level=1)
    add_p(
        doc,
        "The hotel_portal database serves as the core relational persistence layer for the Intelligent Hotel "
        "Reservation and Guest Service Portal. Designed for MySQL 8 using InnoDB and utf8mb4, the schema provides "
        "reliable transaction processing, deterministic constraint naming, full foreign key referential integrity, "
        "and an append-only audit trail. The database models are structured with one file per table under app/model/ "
        "and managed using Alembic migrations with naming conventions for deterministic schema evolution.",
    )

    add_callout(
        doc,
        "FIVE ARCHITECTURAL ZONES:",
        "The schema is organized into five functional zones: (1) Access Control (users, roles, permissions, user_roles, "
        "role_permissions), (2) Rooms (room_types, rooms), (3) Guests and Bookings (guests, reservations), "
        "(4) Guest Services (service_categories, service_requests), and (5) Audit Trail (audit_logs).",
        bar_color="A9C7EE",
        bg_color="EAF2FC",
        text_color="2F4A6B",
    )

    # -------------------------------------------------------------
    # SECTION 1: LANDSCAPE PAGE FOR FIGURE 1
    # -------------------------------------------------------------
    s_fig1 = doc.add_section()
    s_fig1.orientation = WD_ORIENT.LANDSCAPE
    s_fig1.page_width = Inches(11.0)
    s_fig1.page_height = Inches(8.5)
    s_fig1.top_margin = Inches(0.5)
    s_fig1.bottom_margin = Inches(0.5)
    s_fig1.left_margin = Inches(0.5)
    s_fig1.right_margin = Inches(0.5)

    add_heading(doc, "Figure 1: High-Level System Overview ERD", level=1)
    add_p(
        doc,
        "A high-level structural map grouping all 12 tables into colour-coded zones with functional relationship verbs and standard crow's foot notation. Users is positioned in the centre as the authentication hub.",
    )

    if os.path.exists(FIG1_PNG):
        doc.add_picture(FIG1_PNG, height=Inches(5.5))
        p_cap = doc.add_paragraph(
            "Figure 1: System overview with colour-coded zones, relationship verbs, and crow's foot notation."
        )
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(3)
        for r in p_cap.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.italic = True
            r.font.color.rgb = RGBColor(138, 148, 166)

    # -------------------------------------------------------------
    # SECTION 2: LANDSCAPE PAGE FOR FIGURE 2A
    # -------------------------------------------------------------
    s_fig2a = doc.add_section()
    s_fig2a.orientation = WD_ORIENT.LANDSCAPE
    s_fig2a.page_width = Inches(11.0)
    s_fig2a.page_height = Inches(8.5)
    s_fig2a.top_margin = Inches(0.5)
    s_fig2a.bottom_margin = Inches(0.5)
    s_fig2a.left_margin = Inches(0.5)
    s_fig2a.right_margin = Inches(0.5)

    add_heading(doc, "Figure 2A: Detailed ERD – Access Control & Audit Trail", level=1)
    add_p(
        doc,
        "Detailed entity cards for the security perimeter and historical ledger: users, roles, permissions, user_roles, role_permissions, and audit_logs. Shows all columns, types, constraint badges, and architecture callouts.",
    )

    if os.path.exists(FIG2A_PNG):
        doc.add_picture(FIG2A_PNG, height=Inches(5.5))
        p_cap = doc.add_paragraph(
            "Figure 2A: Access Control and Audit Trail cards with RBAC relationships, types, constraints, and architecture notes."
        )
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(3)
        for r in p_cap.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.italic = True
            r.font.color.rgb = RGBColor(138, 148, 166)

    # -------------------------------------------------------------
    # SECTION 3: LANDSCAPE PAGE FOR FIGURE 2B
    # -------------------------------------------------------------
    s_fig2b = doc.add_section()
    s_fig2b.orientation = WD_ORIENT.LANDSCAPE
    s_fig2b.page_width = Inches(11.0)
    s_fig2b.page_height = Inches(8.5)
    s_fig2b.top_margin = Inches(0.5)
    s_fig2b.bottom_margin = Inches(0.5)
    s_fig2b.left_margin = Inches(0.5)
    s_fig2b.right_margin = Inches(0.5)

    add_heading(doc, "Figure 2B: Detailed ERD – Operations, Inventory & Guest Services", level=1)
    add_p(
        doc,
        "Detailed entity cards for operational domains: guests, reservations, room_types, rooms, service_categories, and service_requests with the authentication reference (users). Shows full attribute specifications, foreign key actions, and business rules.",
    )

    if os.path.exists(FIG2B_PNG):
        doc.add_picture(FIG2B_PNG, height=Inches(5.5))
        p_cap = doc.add_paragraph(
            "Figure 2B: Operational domain cards with foreign key actions, composite indexes, and business rule callouts."
        )
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(3)
        for r in p_cap.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.italic = True
            r.font.color.rgb = RGBColor(138, 148, 166)

    # -------------------------------------------------------------
    # SECTION 4: PORTRAIT FOR REMAINING CONTENT
    # -------------------------------------------------------------
    s_body = doc.add_section()
    s_body.orientation = WD_ORIENT.PORTRAIT
    s_body.page_width = Inches(8.5)
    s_body.page_height = Inches(11.0)
    s_body.top_margin = Inches(0.8)
    s_body.bottom_margin = Inches(0.8)
    s_body.left_margin = Inches(0.8)
    s_body.right_margin = Inches(0.8)

    # -------------------------------------------------------------
    # SECTION 2: ACCESS CONTROL AND AUDIT TRAIL
    # -------------------------------------------------------------
    add_heading(doc, "2. Access Control and Audit Trail", level=1)

    add_heading(doc, "2.1 Role-Based Access Control Architecture (RBAC)", level=2)
    add_p(
        doc,
        "The hotel_portal system enforces security through a standard Role-Based Access Control (RBAC) pattern: "
        "users -> user_roles -> roles -> role_permissions -> permissions. "
        "Instead of granting individual access rights directly to specific user accounts, permissions are grouped into "
        "named roles (guest, reception_staff, administrator). Users are assigned one or more roles through the user_roles "
        "junction table. When an authenticated user attempts an action, the application verifies whether any of the user's "
        "assigned roles contains the required permission token.",
    )

    add_heading(doc, "2.2 Role Permission Design Matrix", level=2)
    add_p(
        doc,
        "The table below illustrates the intended capability distribution across the three standard roles in the portal:",
    )

    perm_table_data = [
        ("reservation.create", "Submit or book a new room reservation", "✓", "✓", "✓"),
        ("reservation.view_own", "View own booking history and status", "✓", "✓", "✓"),
        (
            "reservation.view_all",
            "View all reservations across the hotel",
            "—",
            "✓",
            "✓",
        ),
        (
            "reservation.update",
            "Modify reservation dates, room assignment, or notes",
            "—",
            "✓",
            "✓",
        ),
        (
            "reservation.check_in",
            "Process guest arrival and activate stay",
            "—",
            "✓",
            "✓",
        ),
        (
            "reservation.check_out",
            "Process guest departure and close reservation",
            "—",
            "✓",
            "✓",
        ),
        (
            "reservation.cancel_own",
            "Cancel own booking before stay date",
            "✓",
            "✓",
            "✓",
        ),
        (
            "reservation.cancel_any",
            "Cancel any reservation regardless of creator",
            "—",
            "✓",
            "✓",
        ),
        (
            "room.view_status",
            "View physical room occupancy and service state",
            "—",
            "✓",
            "✓",
        ),
        (
            "room.manage",
            "Add, modify, or take physical rooms out of service",
            "—",
            "—",
            "✓",
        ),
        (
            "room_type.manage",
            "Create room types and adjust baseline nightly rates",
            "—",
            "—",
            "✓",
        ),
        (
            "service_request.create",
            "Submit a service or maintenance ticket",
            "✓",
            "✓",
            "✓",
        ),
        (
            "service_request.view_own",
            "View service tickets linked to own reservation",
            "✓",
            "✓",
            "✓",
        ),
        (
            "service_request.view_all",
            "View all active tickets across all rooms",
            "—",
            "✓",
            "✓",
        ),
        (
            "service_request.assign",
            "Assign staff members to handle service tickets",
            "—",
            "✓",
            "✓",
        ),
        (
            "service_request.update_status",
            "Update ticket progress (In Progress, Completed)",
            "—",
            "✓",
            "✓",
        ),
        (
            "service_category.manage",
            "Add or edit service categories (e.g., laundry)",
            "—",
            "—",
            "✓",
        ),
        ("guest.view_all", "Access guest directory and profile records", "—", "✓", "✓"),
        ("guest.manage", "Update or correct guest profile details", "—", "✓", "✓"),
        ("user.manage", "Create, edit, or deactivate user accounts", "—", "—", "✓"),
        (
            "role.manage",
            "Assign roles to users and configure role permissions",
            "—",
            "—",
            "✓",
        ),
        (
            "audit_log.view",
            "Inspect historical audit ledger and JSON snapshots",
            "—",
            "—",
            "✓",
        ),
    ]

    tbl_p = doc.add_table(rows=1 + len(perm_table_data), cols=5)
    tbl_p.alignment = WD_TABLE_ALIGNMENT.CENTER
    p_widths = [1.8, 2.7, 0.7, 0.9, 0.8]

    hdr_p = tbl_p.rows[0].cells
    hdr_p[0].paragraphs[0].text = "Permission Code"
    hdr_p[1].paragraphs[0].text = "Description / Capability Scope"
    hdr_p[2].paragraphs[0].text = "Guest"
    hdr_p[3].paragraphs[0].text = "Reception"
    hdr_p[4].paragraphs[0].text = "Admin"
    style_table_header(tbl_p.rows[0], p_widths)

    for r_i, r_data in enumerate(perm_table_data):
        c_row = tbl_p.rows[r_i + 1].cells
        for col_j in range(5):
            c_row[col_j].paragraphs[0].text = r_data[col_j]
            if col_j >= 2:
                c_row[col_j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        style_table_data(
            tbl_p.rows[r_i + 1], is_even=(r_i % 2 == 1), col_widths=p_widths
        )

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_heading(doc, "2.3 Append-Only Audit Trail", level=2)
    add_p(
        doc,
        "The audit_logs table serves as an immutable, write-once ledger capturing every state-altering operation "
        "in the hotel portal (LOGIN, CREATE, UPDATE, DELETE, STATUS_CHANGE). It records the actor (user_id), the affected "
        "table (entity_name), the specific record key (entity_id), before-and-after state deltas stored in native JSON "
        "(old_values, new_values), client IP address, and timestamp.",
    )
    add_callout(
        doc,
        "CALLOUT 5 — WHY AUDIT_LOGS IS APPEND-ONLY:",
        "Audit log records are never edited or deleted under any circumstance. If a user account is removed, foreign key "
        "ON DELETE SET NULL ensures the log entry remains intact. The table records changes across all system entities "
        "using entity_name and entity_id, providing complete historical traceability without needing separate log tables.",
        bar_color="F2B5BE",
        bg_color="FCEDEF",
        text_color="7A3A44",
    )

    # -------------------------------------------------------------
    # SECTION 3: DATA DICTIONARY
    # -------------------------------------------------------------
    add_heading(doc, "3. Comprehensive Data Dictionary", level=1)
    add_p(
        doc,
        "This section details all 12 database tables, their attributes, MySQL 8 data types, constraints, and business logic. "
        "Every table uses the InnoDB storage engine and utf8mb4 character set. Primary keys are INT UNSIGNED AUTO_INCREMENT "
        "unless explicitly noted (user_roles and role_permissions use composite keys; audit_logs uses BIGINT UNSIGNED).",
    )

    tables_data = [
        {
            "name": "3.1 users",
            "desc": "Authentication table storing user credentials, account status, and timestamps.",
            "note": "Root identity entity. Links M:N with roles via user_roles, and 1:1 with guests.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for user account.",
                ),
                (
                    "username",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Unique handle used for account login.",
                ),
                (
                    "email",
                    "VARCHAR(100)",
                    "NOT NULL, UNIQUE",
                    "Unique user email address for notifications and login.",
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
                    "Account status flag: active (true) or deactivated (false).",
                ),
                (
                    "last_login_at",
                    "DATETIME",
                    "NULL",
                    "Timestamp of most recent successful user login.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Audit timestamp recording account creation.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Audit timestamp tracking last account modification.",
                ),
            ],
        },
        {
            "name": "3.2 roles",
            "desc": "Catalog of access control roles.",
            "note": "Standard roles: guest, reception_staff, administrator.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for the role.",
                ),
                (
                    "name",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Unique role name (guest, reception_staff, administrator).",
                ),
                (
                    "description",
                    "VARCHAR(255)",
                    "NULL",
                    "Human-readable description of role duties and scope.",
                ),
            ],
        },
        {
            "name": "3.3 permissions",
            "desc": "Catalog of fine-grained system capability tokens.",
            "note": "Examples: reservation.create, room.manage, service_request.view_all.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for the permission.",
                ),
                (
                    "code",
                    "VARCHAR(100)",
                    "NOT NULL, UNIQUE",
                    "Unique machine-readable permission code.",
                ),
                (
                    "description",
                    "VARCHAR(255)",
                    "NULL",
                    "Human-readable description of granted capability.",
                ),
            ],
        },
        {
            "name": "3.4 user_roles",
            "desc": "Junction table establishing Many-to-Many link between users and roles.",
            "note": "Composite primary key (user_id, role_id). ON DELETE CASCADE removes junction records if user or role is deleted.",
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
            "name": "3.5 role_permissions",
            "desc": "Junction table establishing Many-to-Many link between roles and permissions.",
            "note": "Composite primary key (role_id, permission_id). ON DELETE CASCADE removes junction records if role or permission is deleted.",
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
            "name": "3.6 guests",
            "desc": "Guest customer profiles containing contact and address information.",
            "note": "Strict 1:1 relationship with users via UNIQUE user_id with ON DELETE RESTRICT.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for guest profile.",
                ),
                (
                    "user_id",
                    "INTEGER UNSIGNED",
                    "FK -> users.id, NOT NULL, UNIQUE, ON DELETE RESTRICT",
                    "One-to-one foreign key link to users table.",
                ),
                ("first_name", "VARCHAR(50)", "NOT NULL", "Guest legal given name."),
                ("last_name", "VARCHAR(50)", "NOT NULL", "Guest legal family surname."),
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
                    "Guest residential or billing street address.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Audit timestamp recording guest profile creation.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Audit timestamp tracking last guest profile modification.",
                ),
            ],
        },
        {
            "name": "3.7 room_types",
            "desc": "Room classifications, occupancy limits, and baseline nightly rates.",
            "note": "Includes CHECK constraints: capacity > 0 and nightly_rate >= 0.00.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for room classification.",
                ),
                (
                    "name",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Unique room classification name (e.g., Deluxe Suite).",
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
                    "Maximum guest occupancy for this room category.",
                ),
                (
                    "nightly_rate",
                    "DECIMAL(10,2)",
                    "NOT NULL, CHECK (nightly_rate >= 0)",
                    "Current baseline daily rate in currency units.",
                ),
            ],
        },
        {
            "name": "3.8 rooms",
            "desc": "Physical room units associated with a room type.",
            "note": "Room availability is NOT stored on this table; it is dynamically calculated from reservations.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for the physical room unit.",
                ),
                (
                    "room_number",
                    "VARCHAR(10)",
                    "NOT NULL, UNIQUE",
                    "Unique room door number (e.g., 101, 302B).",
                ),
                ("floor", "TINYINT", "NULL", "Floor level where the room is situated."),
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
                    "Operational flag: true if in service, false if under maintenance.",
                ),
            ],
        },
        {
            "name": "3.9 reservations",
            "desc": "Stay bookings with fixed pricing snapshots and lifecycle statuses.",
            "note": "Multi-column index on (room_id, check_in, check_out) supports fast collision checking.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for reservation.",
                ),
                (
                    "booking_reference",
                    "VARCHAR(20)",
                    "NOT NULL, UNIQUE",
                    "Customer-facing unique booking reference alphanumeric code.",
                ),
                (
                    "guest_id",
                    "INTEGER UNSIGNED",
                    "FK -> guests.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing guest holding the booking.",
                ),
                (
                    "room_id",
                    "INTEGER UNSIGNED",
                    "FK -> rooms.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing assigned physical room.",
                ),
                ("check_in", "DATE", "NOT NULL", "Scheduled check-in arrival date."),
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
                    "Locked nightly rate snapshot on the booking date.",
                ),
                (
                    "status",
                    "VARCHAR(20)",
                    "NOT NULL, DEFAULT 'Pending', CHECK IN (...)",
                    "Lifecycle status: Pending, Confirmed, Checked-in, Checked-out, Cancelled.",
                ),
                (
                    "created_by",
                    "INTEGER UNSIGNED",
                    "FK -> users.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing user who originated the reservation.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Audit timestamp recording reservation creation.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Audit timestamp tracking last reservation modification.",
                ),
            ],
        },
        {
            "name": "3.10 service_categories",
            "desc": "Service classification lookup.",
            "note": "Standard categories: housekeeping, maintenance, laundry.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for service classification.",
                ),
                (
                    "name",
                    "VARCHAR(50)",
                    "NOT NULL, UNIQUE",
                    "Unique service category name.",
                ),
            ],
        },
        {
            "name": "3.11 service_requests",
            "desc": "Operational guest service tickets associated with reservations.",
            "note": "Foreign key assigned_to uses ON DELETE SET NULL to preserve tickets if staff accounts are deleted.",
            "cols": [
                (
                    "id",
                    "INTEGER UNSIGNED",
                    "PK, AUTO_INCREMENT, NOT NULL",
                    "Surrogate primary key for service ticket.",
                ),
                (
                    "reservation_id",
                    "INTEGER UNSIGNED",
                    "FK -> reservations.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing active reservation.",
                ),
                (
                    "category_id",
                    "INTEGER UNSIGNED",
                    "FK -> service_categories.id, NOT NULL, ON DELETE RESTRICT",
                    "Foreign key referencing service category.",
                ),
                (
                    "description",
                    "TEXT",
                    "NOT NULL",
                    "Detailed textual description of the request.",
                ),
                (
                    "assigned_to",
                    "INTEGER UNSIGNED",
                    "FK -> users.id, NULL, ON DELETE SET NULL",
                    "Foreign key referencing assigned staff member.",
                ),
                (
                    "status",
                    "VARCHAR(20)",
                    "NOT NULL, DEFAULT 'Submitted', CHECK IN (...)",
                    "Workflow status: Submitted, Assigned, In Progress, Completed.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Audit timestamp recording ticket submission.",
                ),
                (
                    "updated_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE",
                    "Audit timestamp tracking last ticket modification.",
                ),
                (
                    "completed_at",
                    "DATETIME",
                    "NULL",
                    "Timestamp when service request was marked Completed.",
                ),
            ],
        },
        {
            "name": "3.12 audit_logs",
            "desc": "Append-only audit trail logging system mutations.",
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
                    "Foreign key referencing user actor (NULL for system actions).",
                ),
                (
                    "action",
                    "VARCHAR(30)",
                    "NOT NULL",
                    "Action type: LOGIN, CREATE, UPDATE, DELETE, STATUS_CHANGE.",
                ),
                (
                    "entity_name",
                    "VARCHAR(50)",
                    "NOT NULL",
                    "Name of affected database table (e.g., reservations, rooms).",
                ),
                (
                    "entity_id",
                    "INTEGER UNSIGNED",
                    "NULL",
                    "Primary key identifier of affected table record.",
                ),
                (
                    "old_values",
                    "JSON",
                    "NULL",
                    "JSON snapshot of record values prior to mutation.",
                ),
                (
                    "new_values",
                    "JSON",
                    "NULL",
                    "JSON snapshot of record values following mutation.",
                ),
                (
                    "ip_address",
                    "VARCHAR(45)",
                    "NULL",
                    "Originating client IPv4 or IPv6 address.",
                ),
                (
                    "created_at",
                    "DATETIME",
                    "NOT NULL, DEFAULT CURRENT_TIMESTAMP",
                    "Immutable timestamp recording event occurrence.",
                ),
            ],
        },
    ]

    col_widths = [1.2, 1.4, 2.1, 2.2]

    for t in tables_data:
        add_heading(doc, t["name"], level=2)
        add_p(doc, t["desc"])

        tbl = doc.add_table(rows=1 + len(t["cols"]), cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

        hdr_cells = tbl.rows[0].cells
        hdr_cells[0].paragraphs[0].text = "Column"
        hdr_cells[1].paragraphs[0].text = "Data Type"
        hdr_cells[2].paragraphs[0].text = "Constraints"
        hdr_cells[3].paragraphs[0].text = "Description & Comments"
        style_table_header(tbl.rows[0], col_widths)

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
        add_callout(
            doc,
            "DESIGN NOTE:",
            t["note"],
            bar_color="DDE4EE",
            bg_color="FAFBFD",
            text_color="3B4558",
        )

    # -------------------------------------------------------------
    # SECTION 4: RELATIONSHIPS MATRIX
    # -------------------------------------------------------------
    add_heading(doc, "4. Entity Relationships & Foreign Key Integrity Matrix", level=1)
    add_p(
        doc,
        "Referential integrity across all 11 relationships is strictly enforced via foreign keys with explicit "
        "ON DELETE actions. Bidirectional navigation in the Python application is enabled via SQLAlchemy back_populates bindings.",
    )

    add_callout(
        doc,
        "CALLOUT 4 — ON DELETE MEANING:",
        "• CASCADE: When a parent record is deleted, all linked child records are deleted automatically (used for junction tables user_roles and role_permissions).\n"
        "• RESTRICT: Prevents deletion of the parent record as long as any child records reference it (protects historical business records like reservations and rooms).\n"
        "• SET NULL: When a parent record is deleted, the foreign key column in child records is set to NULL (used for assigned staff and audit actors so records are never lost).",
        bar_color="A8DCC0",
        bg_color="EAF7F0",
        text_color="2F5B46",
    )

    rel_matrix = [
        (
            "users M:N roles",
            "user_roles.user_id -> users.id\nuser_roles.role_id -> roles.id",
            "CASCADE",
            "User.roles <-> Role.users",
            "Allows assigning multiple roles to users. Deleting a user or role removes junction rows.",
        ),
        (
            "roles M:N permissions",
            "role_permissions.role_id -> roles.id\nrole_permissions.permission_id -> permissions.id",
            "CASCADE",
            "Role.permissions <-> Permission.roles",
            "Maps permissions to roles. Deleting a role or permission removes junction rows.",
        ),
        (
            "users 1:1 guests",
            "guests.user_id -> users.id (UNIQUE)",
            "RESTRICT",
            "User.guest <-> Guest.user",
            "Links a guest profile to a user account. Cannot delete user while guest profile exists.",
        ),
        (
            "guests 1:N reservations",
            "reservations.guest_id -> guests.id",
            "RESTRICT",
            "Guest.reservations <-> Reservation.guest",
            "A guest can make multiple reservations. Cannot delete guest with existing reservations.",
        ),
        (
            "rooms 1:N reservations",
            "reservations.room_id -> rooms.id",
            "RESTRICT",
            "Room.reservations <-> Reservation.room",
            "A physical room hosts multiple stays over time. Cannot delete room with reservations.",
        ),
        (
            "room_types 1:N rooms",
            "rooms.room_type_id -> room_types.id",
            "RESTRICT",
            "RoomType.rooms <-> Room.room_type",
            "A room type classifies physical rooms. Cannot delete room type with active rooms.",
        ),
        (
            "reservations 1:N service_requests",
            "service_requests.reservation_id -> reservations.id",
            "RESTRICT",
            "Reservation.service_requests <-> ServiceRequest.reservation",
            "Tickets belong to a specific reservation stay. Cannot delete reservation with tickets.",
        ),
        (
            "service_categories 1:N service_requests",
            "service_requests.category_id -> service_categories.id",
            "RESTRICT",
            "ServiceCategory.service_requests <-> ServiceRequest.category",
            "Categories group tickets. Cannot delete category while referenced by tickets.",
        ),
        (
            "users 1:N service_requests",
            "service_requests.assigned_to -> users.id",
            "SET NULL",
            "User.assigned_service_requests <-> ServiceRequest.assigned_staff",
            "Assigns staff to tickets. Deleting a staff user sets assigned_to to NULL, preserving ticket.",
        ),
        (
            "users 1:N reservations",
            "reservations.created_by -> users.id",
            "RESTRICT",
            "User.created_reservations <-> Reservation.creator",
            "Tracks who created the reservation. Cannot delete user who created active bookings.",
        ),
        (
            "users 1:N audit_logs",
            "audit_logs.user_id -> users.id",
            "SET NULL",
            "User.audit_logs <-> AuditLog.user",
            "Tracks user actions. Deleting a user sets user_id to NULL, preserving the immutable audit log.",
        ),
    ]

    r_widths = [1.3, 1.6, 0.9, 1.4, 1.7]
    tbl_r = doc.add_table(rows=1 + len(rel_matrix), cols=5)
    tbl_r.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_r = tbl_r.rows[0].cells
    hdr_r[0].paragraphs[0].text = "Relationship"
    hdr_r[1].paragraphs[0].text = "Foreign Key Path"
    hdr_r[2].paragraphs[0].text = "On Delete"
    hdr_r[3].paragraphs[0].text = "ORM back_populates"
    hdr_r[4].paragraphs[0].text = "Business Rationale & Meaning"
    style_table_header(tbl_r.rows[0], r_widths)

    for idx, r_row in enumerate(rel_matrix):
        c_row = tbl_r.rows[idx + 1].cells
        for col_i in range(5):
            c_row[col_i].paragraphs[0].text = r_row[col_i]
        style_table_data(
            tbl_r.rows[idx + 1], is_even=(idx % 2 == 1), col_widths=r_widths
        )

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # -------------------------------------------------------------
    # SECTION 5: NORMALIZATION EXPLANATION (PLAIN ENGLISH)
    # -------------------------------------------------------------
    add_heading(
        doc, "5. Database Normalization (1NF to 3NF) in Plain Language", level=1
    )
    add_p(
        doc,
        "Database normalization is a way of organizing tables and columns to avoid repeating data and prevent mistakes "
        "when adding, updating, or deleting records. The hotel_portal database is designed in Third Normal Form (3NF). "
        "Here is what that means in simple terms.",
    )

    add_heading(
        doc, "5.1 First Normal Form (1NF): Single Values and Unique Rows", level=2
    )
    add_p(
        doc,
        "A table is in First Normal Form when every cell contains only one single piece of data (atomic values), and "
        "every row can be uniquely identified by a primary key.\n\n"
        "How our schema follows 1NF:\n"
        "• No lists in a single cell: We never store multiple roles or permissions in a single column separated by commas "
        "(such as 'guest,receptionist'). Instead, each link has its own row in the user_roles or role_permissions table.\n"
        "• Separate first and last names: In the guests table, first_name and last_name are kept in separate columns rather "
        "than combined into one field.\n"
        "• Unique primary keys: Every table has an explicit primary key. Most tables have an auto-incrementing id column, "
        "while junction tables use composite primary keys like (user_id, role_id).",
    )

    add_heading(doc, "5.2 Second Normal Form (2NF): No Partial Dependencies", level=2)
    add_p(
        doc,
        "A table is in Second Normal Form when it is already in 1NF, and every column depends on the whole primary key, "
        "not just a part of it. This rule only matters for tables with composite primary keys (keys made of two or more columns).\n\n"
        "How our schema follows 2NF:\n"
        "• In our schema, only two tables have composite primary keys: user_roles (user_id, role_id) and role_permissions "
        "(role_id, permission_id). Neither table has extra columns. Because they only hold the two foreign key columns that make up "
        "the key itself, it is impossible for any column to depend on only part of the key.\n"
        "• All other tables have a single id column as their primary key. In a single-column primary key table, partial "
        "dependency cannot happen.",
    )

    add_heading(doc, "5.3 Third Normal Form (3NF): No Transitive Dependencies", level=2)
    add_p(
        doc,
        "A table is in Third Normal Form when it is in 2NF, and no non-key column depends on another non-key column "
        "(no dependency chains like A determines B, and B determines C).\n\n"
        "How our schema follows 3NF:\n"
        "• Why guests is a separate table from users: Guests is kept separate because only guest users have personal profile "
        "details (first_name, last_name, phone, address), while staff and administrator accounts do not. If guest details were "
        "placed directly in users, staff rows would have blank/NULL fields, and personal guest profile details would be mixed with "
        "system login accounts.\n"
        "• Room rates and capacities in room_types: In the rooms table, we store room_type_id instead of repeating the nightly "
        "price and capacity for every single room. If prices were stored directly in rooms, changing the price of a room category "
        "would require updating dozens of rows, risking inconsistencies.\n"
        "• Service categories lookup: Service requests point to service_categories.id instead of repeating category names like "
        "'housekeeping' as free text.",
    )

    add_heading(doc, "5.4 Two Key Practical Design Decisions", level=2)
    add_p(
        doc,
        "In real-world hotel software, two specific design decisions balance theoretical normalization with practical business needs:\n\n"
        "1. Why rate_at_booking is stored on reservations (Callout 2):\n"
        "A strict theoretical approach might suggest looking up the room price at query time by joining room_types. However, "
        "hotel room rates change over time (such as seasonal pricing). If the hotel raises the rate of a Deluxe Suite next year, "
        "it must not retroactively change what a guest paid for a stay last month. Storing rate_at_booking directly on the reservation "
        "freezes the exact agreed price on the booking date.\n\n"
        "2. Why room availability is calculated rather than stored (Callout 1):\n"
        "The rooms table does not have an is_available column. A room is not simply 'available' or 'unavailable' in general—it is "
        "available for specific dates. Storing a boolean flag would cause errors when two guests search for different dates or when "
        "updating past bookings. Instead, availability is calculated by checking whether any conflicting reservation overlaps the requested stay.",
    )

    # -------------------------------------------------------------
    # SECTION 6: BUSINESS RULES FOR THE NEXT PHASE
    # -------------------------------------------------------------
    add_heading(doc, "6. Business Rules for the Next Phase", level=1)
    add_p(
        doc,
        "This section documents the business validation rules and status lifecycles that will be implemented in the "
        "application service layer in the next development phase. The database schema provides the underlying fields and "
        "CHECK constraints, while the service layer enforces the workflow transitions and conflict detection.",
    )

    add_heading(doc, "6.1 Room Availability & Date Overlap Formula", level=2)
    add_p(
        doc,
        "To check whether a physical room is available for a requested stay from new_check_in to new_check_out, the application "
        "queries the reservations table for any conflicting bookings on that room.\n\n"
        "A reservation counts as a conflict if and only if both conditions are met:\n"
        "1. Date Overlap Formula: new_check_in < existing_check_out AND new_check_out > existing_check_in\n"
        "2. Conflicting Statuses: The existing reservation has status IN ('Pending', 'Confirmed', 'Checked-in').\n\n"
        "Reservations with status 'Checked-out' (stay completed) or 'Cancelled' (booking voided) do NOT conflict with new bookings. "
        "The composite index on reservations (room_id, check_in, check_out) allows MySQL to execute this overlap query with high efficiency.",
    )

    add_callout(
        doc,
        "CALLOUT 3 — DATE OVERLAP FORMULA:",
        "new_check_in < existing_check_out AND new_check_out > existing_check_in\n\n"
        "This formula correctly detects all four overlap cases: (a) new stay completely covers existing stay, "
        "(b) new stay falls inside existing stay, (c) new stay starts before and ends during existing stay, and "
        "(d) new stay starts during and ends after existing stay. It correctly permits back-to-back bookings where a new guest "
        "checks in on the same day an existing guest checks out (new_check_in = existing_check_out).",
        bar_color="A8DCC0",
        bg_color="EAF7F0",
        text_color="2F5B46",
    )

    add_heading(doc, "6.2 Reservation Status Lifecycle Flow", level=2)
    add_p(
        doc,
        "The status column in reservations supports five values validated by a CHECK constraint. In the service layer, "
        "transitions follow a strict lifecycle:\n"
        "• Pending -> Confirmed: Reservation submitted and confirmed by staff.\n"
        "• Confirmed -> Checked-in: Guest arrives at the front desk and checks in.\n"
        "• Checked-in -> Checked-out: Guest departs; stay is finalized and room freed for cleaning.\n"
        "• Pending -> Cancelled or Confirmed -> Cancelled: Booking cancelled before arrival.\n"
        "• Terminal states: Checked-out and Cancelled cannot transition to any other status.",
    )

    add_heading(doc, "6.3 Service Request Status Lifecycle Flow", level=2)
    add_p(
        doc,
        "The status column in service_requests supports four values validated by a CHECK constraint. The service layer "
        "enforces the following operational progression:\n"
        "• Submitted -> Assigned: Ticket submitted by guest; front desk assigns a staff member (assigned_to).\n"
        "• Assigned -> In Progress: Assigned staff member acknowledges and starts work.\n"
        "• In Progress -> Completed: Work completed; system records completed_at timestamp.\n"
        "• A ticket cannot be completed without an assigned staff member.",
    )

    add_callout(
        doc,
        "SERVICE LAYER ENFORCEMENT NOTE:",
        "These workflow rules and date calculations are documented here for phase 2 implementation. The database layer "
        "strictly enforces domain integrity (CHECK constraints and foreign keys), while the upcoming service layer "
        "will handle application-level validation, concurrency locking, and status transitions.",
        bar_color="CDBDF0",
        bg_color="F2EEFC",
        text_color="4F3F7A",
    )

    # Footers
    setup_page_numbers_in_footer(doc)

    # Save document
    doc.save(DOCX_PATH)
    print(f"Documentation saved successfully to {DOCX_PATH}")


if __name__ == "__main__":
    render_diagrams()
    generate_documentation_docx()
