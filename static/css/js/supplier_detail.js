document.addEventListener("DOMContentLoaded", function () {
    const btn = document.getElementById("exportPDFBtn");
    if (!btn) return;

    const rawJsonEl = document.getElementById("supplier-evals-json");
    const rawJson = rawJsonEl ? rawJsonEl.textContent : "";
    const evals = JSON.parse(rawJson || "[]");

    const supplier = window._supplierDetail || {};
    const supplierName = supplier.name || "Supplier";
    const supplierContact = supplier.contact || "";
    const supplierContactPerson = supplier.contact_person || "";
    const supplierAddress = supplier.address || "";

    btn.onclick = function () {
        const { jsPDF } = window.jspdf || {};
        if (!jsPDF) {
            console.error('jsPDF not available');
            return;
        }

        const doc = new jsPDF({ unit: "mm", format: "a4" });

        let y = 20;
        let page = 1;

        // Footer with page number
        const addFooter = () => {
            doc.setFontSize(9);
            doc.setTextColor(150);
            doc.text("Page " + page, 105, 290, { align: "center" });
            doc.setTextColor(0);
        };

        // Header with title and supplier info
        const drawHeader = () => {
            doc.setFontSize(18);
            doc.setFont("helvetica", "bold");
            doc.text("Supplier Performance Report", 14, y);
            y += 10;

            // Supplier Name
            doc.setFontSize(12);
            doc.setFont("helvetica", "normal");
            doc.text("Supplier: " + supplierName, 14, y);
            y += 6;

            // Supplier contact info
            if (supplierContactPerson) {
                doc.text("Contact person: " + supplierContactPerson, 14, y);
                y += 6;
            }
            if (supplierContact) {
                doc.text("Contact #: " + supplierContact, 14, y);
                y += 6;
            }
            if (supplierAddress) {
                doc.text("Address: " + supplierAddress, 14, y);
                y += 6;
            }

            y += 6;

            // Generation date
            doc.text("Generated: " + new Date().toLocaleString(), 14, y);

            // Divider line
            y += 8;
            doc.setLineWidth(0.3);
            doc.line(14, y, 196, y);
            y += 10;
        };

        drawHeader();

        // Section title
        doc.setFontSize(14);
        doc.setFont("helvetica", "bold");
        doc.text("Evaluations", 14, y);
        y += 10;

        // Evaluations Loop
        evals.forEach((ev) => {
            if (y > 260) {
                addFooter();
                doc.addPage();
                page++;
                y = 20;
                drawHeader();
                doc.setFontSize(14);
                doc.setFont("helvetica", "bold");
                doc.text("Evaluations (continued)", 14, y);
                y += 10;
            }

            // Date + rating
            doc.setFontSize(11);
            doc.setFont("helvetica", "bold");
            doc.text(ev.date + " — " + "Rating: " + ev.rating + "/5.0", 14, y);

            y += 8;

            // Notes
            doc.setFontSize(10);
            doc.setFont("helvetica", "normal");

            const wrapped = doc.splitTextToSize(ev.notes || "", 166);

            const topPadding = 3;
            const bottomPadding = 3;
            const lineHeight = 5;

            const boxHeight = wrapped.length * lineHeight + topPadding + bottomPadding;

            doc.setDrawColor(180);
            doc.setLineWidth(0.2);
            doc.rect(14, y - topPadding, 182, boxHeight);

            doc.text(wrapped, 18, y + lineHeight - 2);

            y += boxHeight + 10;
        });

        addFooter();

        const safeName = supplierName.replace(/[^a-z0-9-_]/gi, "_");
        doc.save(safeName + "_performance.pdf");
    };
});