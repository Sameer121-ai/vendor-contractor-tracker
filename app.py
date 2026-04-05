import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
from vendor_tracker import load_vendors, add_vendor, update_vendor, delete_vendor, get_summary
from report_export import export_to_excel, export_to_pdf

st.set_page_config(page_title="Vendor & Contractor Tracker", layout="wide")
st.title("Vendor & Contractor Tracker")
st.markdown("**Network Deployment Tools | Mohammad Sameeruddin**")
st.divider()

vendors = load_vendors()
summary = get_summary(vendors)

col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
col1.metric("Total", summary["total"])
col2.metric("Scheduled", summary["scheduled"])
col3.metric("In Progress", summary["in_progress"])
col4.metric("Completed", summary["completed"])
col5.metric("Accepted", summary["accepted"])
col6.metric("Rejected", summary["rejected"])
col7.metric("Avg Quality", f"{summary['avg_quality']}/10")

st.divider()

tab1, tab2, tab3 = st.tabs(["Add Vendor", "Update Status", "View All"])

with tab1:
    st.header("Add Vendor / Contractor")
    col1, col2, col3 = st.columns(3)
    with col1:
        vendor_name = st.text_input("Vendor Name", value="Cisco Systems")
        contact_name = st.text_input("Contact Name", value="John Smith")
        contact_email = st.text_input("Contact Email", value="john@cisco.com")
        contact_phone = st.text_input("Contact Phone", value="+1-555-0100")
    with col2:
        work_order = st.text_input("Work Order #", value="WO-TX-2025-001")
        site_name = st.text_input("Site Name", value="Addison-TX-Edge-01")
        work_type = st.selectbox("Work Type", ["Rack & Stack", "Fiber Installation", "Device Configuration", "Testing & Commissioning", "Maintenance", "Decommission"])
        engineer = st.text_input("Assigned Engineer", value="Mohammad Sameeruddin")
    with col3:
        start_date = st.date_input("Start Date")
        end_date = st.date_input("End Date")

    if st.button("Add Vendor", type="primary"):
        existing = [v["work_order"] for v in vendors]
        if work_order in existing:
            st.error("Work Order already exists!")
        else:
            add_vendor(vendor_name, contact_name, contact_email, contact_phone, work_order, site_name, work_type, str(start_date), str(end_date), engineer)
            st.success(f"Vendor {vendor_name} added successfully!")
            st.rerun()

with tab2:
    st.header("Update Vendor Status")
    if not vendors:
        st.info("No vendors added yet!")
    else:
        work_orders = [v["work_order"] for v in vendors]
        selected_wo = st.selectbox("Select Work Order", work_orders)
        selected = next((v for v in vendors if v["work_order"] == selected_wo), None)

        if selected:
            st.markdown(f"**Vendor:** {selected['vendor_name']} | **Site:** {selected['site_name']} | **Work Type:** {selected['work_type']}")
            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                status = st.selectbox("Status", ["Scheduled", "In Progress", "Completed", "Cancelled"], index=["Scheduled", "In Progress", "Completed", "Cancelled"].index(selected["status"]))
                quality_score = st.slider("Quality Score (0-10)", min_value=0, max_value=10, value=selected["quality_score"])
            with col2:
                quality_accepted = st.checkbox("Quality Accepted", value=selected["quality_accepted"])
            notes = st.text_area("Notes", value=selected["notes"])

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Update", type="primary"):
                    update_vendor(selected_wo, status, quality_score, quality_accepted, notes)
                    st.success(f"Work Order {selected_wo} updated!")
                    st.rerun()
            with col2:
                if st.button("Delete", type="secondary"):
                    delete_vendor(selected_wo)
                    st.success(f"Work Order {selected_wo} deleted!")
                    st.rerun()

with tab3:
    st.header("All Vendors & Contractors")
    if not vendors:
        st.info("No vendors added yet!")
    else:
        col1, col2 = st.columns(2)
        with col1:
            status_filter = st.selectbox("Filter by Status", ["All", "Scheduled", "In Progress", "Completed", "Cancelled"])
        with col2:
            type_filter = st.selectbox("Filter by Work Type", ["All", "Rack & Stack", "Fiber Installation", "Device Configuration", "Testing & Commissioning", "Maintenance", "Decommission"])

        filtered = vendors
        if status_filter != "All":
            filtered = [v for v in filtered if v["status"] == status_filter]
        if type_filter != "All":
            filtered = [v for v in filtered if v["work_type"] == type_filter]

        for v in filtered:
            with st.expander(f"{v['work_order']} — {v['vendor_name']} — {v['site_name']} — {v['status']}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Vendor:** {v['vendor_name']}")
                    st.write(f"**Contact:** {v['contact_name']}")
                    st.write(f"**Email:** {v['contact_email']}")
                    st.write(f"**Phone:** {v['contact_phone']}")
                with col2:
                    st.write(f"**Work Type:** {v['work_type']}")
                    st.write(f"**Engineer:** {v['engineer']}")
                    st.write(f"**Start Date:** {v['start_date']}")
                    st.write(f"**End Date:** {v['end_date']}")
                with col3:
                    st.write(f"**Quality Score:** {v['quality_score']}/10")
                    st.write(f"**Quality Accepted:** {'Yes' if v['quality_accepted'] else 'No'}")
                    st.write(f"**Last Updated:** {v['last_updated']}")
                if v["notes"]:
                    st.write(f"**Notes:** {v['notes']}")

        st.divider()
        st.header("Quality Analysis")
        col1, col2 = st.columns(2)
        with col1:
            status_counts = {}
            for v in filtered:
                status_counts[v["status"]] = status_counts.get(v["status"], 0) + 1
            if status_counts:
                fig, ax = plt.subplots(figsize=(5, 4))
                ax.pie(status_counts.values(), labels=status_counts.keys(), autopct="%1.1f%%", colors=["#74b9ff", "#fdcb6e", "#55efc4", "#ff7675"])
                ax.set_title("Work Order Status")
                st.pyplot(fig)
                plt.close()
        with col2:
            scored = [v for v in filtered if v["quality_score"] > 0]
            if scored:
                fig2, ax2 = plt.subplots(figsize=(5, 4))
                ax2.bar([v["vendor_name"][:10] for v in scored], [v["quality_score"] for v in scored], color="#74b9ff")
                ax2.axhline(y=7, color="green", linestyle="--", label="Acceptable (7)")
                ax2.set_xlabel("Vendor")
                ax2.set_ylabel("Quality Score")
                ax2.set_title("Vendor Quality Scores")
                ax2.legend()
                ax2.grid(True, alpha=0.3)
                st.pyplot(fig2)
                plt.close()

        st.divider()
        st.header("Download Reports")
        col1, col2 = st.columns(2)
        with col1:
            excel_file = export_to_excel(filtered)
            with open(excel_file, "rb") as f:
                st.download_button(label="Download Excel Report", data=f, file_name="vendor_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        with col2:
            pdf_file = export_to_pdf(filtered)
            with open(pdf_file, "rb") as f:
                st.download_button(label="Download PDF Report", data=f, file_name="vendor_report.pdf", mime="application/pdf")
