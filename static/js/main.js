// Phase 3 Vanilla JavaScript for Sidebar Toggle, Password Toggle, and Alert Dismiss
document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("sidebar");
    const sidebarToggle = document.getElementById("sidebar-toggle");
    const sidebarClose = document.getElementById("sidebar-close");
    const sidebarOverlay = document.getElementById("sidebar-overlay");

    function openSidebar() {
        if (sidebar) sidebar.classList.add("open");
        if (sidebarOverlay) sidebarOverlay.classList.add("active");
    }

    function closeSidebar() {
        if (sidebar) sidebar.classList.remove("open");
        if (sidebarOverlay) sidebarOverlay.classList.remove("active");
    }

    if (sidebarToggle) {
        sidebarToggle.addEventListener("click", openSidebar);
    }
    if (sidebarClose) {
        sidebarClose.addEventListener("click", closeSidebar);
    }
    if (sidebarOverlay) {
        sidebarOverlay.addEventListener("click", closeSidebar);
    }

    // Show / hide password button on login form
    const toggleButtons = document.querySelectorAll(".toggle-password");
    toggleButtons.forEach(function (btn) {
        btn.addEventListener("click", function () {
            const targetId = btn.getAttribute("data-target");
            const input = document.getElementById(targetId);
            if (!input) return;

            if (input.type === "password") {
                input.type = "text";
                btn.textContent = "Hide";
            } else {
                input.type = "password";
                btn.textContent = "Show";
            }
        });
    });

    // Allow dismissing alert messages
    const alertCloseButtons = document.querySelectorAll(".alert-close");
    alertCloseButtons.forEach(function (btn) {
        btn.addEventListener("click", function () {
            const alertBox = btn.closest(".alert");
            if (alertBox) {
                alertBox.remove();
            }
        });
    });

    // Phase 8: Live total calculation preview on Bill Add/Edit form
    const consultationInput = document.getElementById("id_consultation_fee");
    const otherChargesInput = document.getElementById("id_other_charges");
    const totalPreview = document.getElementById("bill-total-preview");

    function updateBillTotalPreview() {
        if (!consultationInput || !otherChargesInput || !totalPreview) return;
        const consultation = parseFloat(consultationInput.value) || 0;
        const other = parseFloat(otherChargesInput.value) || 0;
        const total = Math.max(0, consultation) + Math.max(0, other);
        totalPreview.textContent = "Rs. " + total.toFixed(2);
    }

    if (consultationInput && otherChargesInput && totalPreview) {
        consultationInput.addEventListener("input", updateBillTotalPreview);
        otherChargesInput.addEventListener("input", updateBillTotalPreview);
        updateBillTotalPreview();
    }

    // Phase 8 & 9: Print Bill / Print Report buttons
    const printBillBtn = document.getElementById("print-bill-btn");
    if (printBillBtn) {
        printBillBtn.addEventListener("click", function () {
            window.print();
        });
    }

    const printReportBtn = document.getElementById("print-report-btn");
    if (printReportBtn) {
        printReportBtn.addEventListener("click", function () {
            window.print();
        });
    }
});
