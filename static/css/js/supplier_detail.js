    document.addEventListener("DOMContentLoaded", function () {
        const btn = document.getElementById("exportPDFBtn");
        const rawJson = document.getElementById("supplier-evals-json").textContent;
        const evals = JSON.parse(rawJson || "[]");

        btn.onclick = function () {
            const { jsPDF } = window.jspdf;
            const doc = new jsPDF();

            const supplierName = "{{ supplier.name|escapejs }}";
            let y = 20;

            // Header
            doc.setFontSize(18);
            doc.text("Supplier Performance Report", 14, y);
            y += 12;

            doc.setFontSize(12);
            doc.text("Supplier: " + supplierName, 14, y);
            y += 8;

            doc.text("Generated: " + new Date().toLocaleString(), 14, y);
            y += 15;

            // Loop evaluations
            evals.forEach((ev) => {
                if (y > 270) { 
                    doc.addPage(); 
                    y = 20; 
                }

                doc.setFontSize(13);
                doc.text(ev.date + " — " + ev.rating + "/5.0", 14, y);
                y += 10;

                doc.setFontSize(10);
                const wrapped = doc.splitTextToSize(ev.notes, 180);
                doc.text(wrapped, 14, y);
                y += wrapped.length * 6 + 8;
            });

            // Save file
            const safeName = supplierName.replace(/[^a-z0-9-_]/gi, "_");
            doc.save(safeName + "_performance.pdf");
        };
    });