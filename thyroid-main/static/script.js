function handleSexChange() {
    const sex = document.getElementById('sex').value;
    const pregCheckbox = document.getElementById('pregnant');
    const warning = document.getElementById('pregnancyWarning');

    if (sex === 'Male') {
        pregCheckbox.checked = false;
        pregCheckbox.disabled = true;
        warning.style.display = 'block';
    } else {
        pregCheckbox.disabled = false;
        warning.style.display = 'none';
    }
}

document.getElementById('triageForm').addEventListener('submit', async function (e) {
    e.preventDefault();

    const btn = document.getElementById('analyzeBtn');
    const originalText = btn.innerHTML;
    btn.innerHTML = 'Computing...';
    btn.disabled = true;

    // Collect Data
    const formData = {
        age: document.getElementById('age').value,
        sex: document.getElementById('sex').value,
        tsh: document.getElementById('tsh').value,
        t3: document.getElementById('t3').value,
        tt4: document.getElementById('tt4').value,
        t4u: document.getElementById('t4u').value,
        fti: document.getElementById('fti').value,

        on_thyroxine: document.getElementById('on_thyroxine').checked,
        on_antithyroid_meds: document.getElementById('on_antithyroid_meds').checked,
        sick: document.getElementById('sick').checked,
        pregnant: document.getElementById('pregnant').checked,
        thyroid_surgery: document.getElementById('thyroid_surgery').checked,
        lithium: document.getElementById('lithium').checked,
        goitre: document.getElementById('goitre').checked,
        tumor: document.getElementById('tumor').checked,
        hypopituitary: document.getElementById('hypopituitary').checked,
        psych: document.getElementById('psych').checked
    };

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        const result = await response.json();

        if (response.ok) {
            displayOutput(result);
        } else {
            alert("Error: " + result.error);
        }

    } catch (err) {
        alert("Network Error: " + err);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

// Store last result for PDF generation
let lastResultData = null;

function displayOutput(data) {
    lastResultData = data; // Save for PDF
    document.getElementById('outputSection').style.display = 'block';


    // Risk
    const r = data.risk;
    document.getElementById('riskValue').innerText = r.category + " Risk (" + r.score + ")";

    // Evidence
    const evBox = document.getElementById('evidenceContent');
    let evHtml = "<ul>";
    data.risk.signals.forEach(s => evHtml += `<li><strong>${s}</strong></li>`);
    data.evidence.evidence.forEach(e => {
        evHtml += `<li>${e.excerpt} <em style="color:#777">(${e.source})</em></li>`;
    });
    evHtml += "</ul>";
    evBox.innerHTML = evHtml;

    // Reasoning
    document.getElementById('reasoningContent').innerText = data.reasoning;

    // Summary
    document.getElementById('summaryContent').innerHTML = data.summary;

    document.getElementById('outputSection').scrollIntoView({ behavior: 'smooth' });
}

function generatePDF() {
    if (!lastResultData) return;

    // 1. Populate Header info
    const dateStr = new Date().toLocaleString();
    document.getElementById('pdfDateHeader').innerText = dateStr;
    document.getElementById('pdfRefID').innerText = "TR-" + Math.floor(Math.random() * 10000);
    document.getElementById('pdfColDate').innerText = dateStr;

    // 2. Populate Patient Details
    const age = document.getElementById('age').value;
    const sex = document.getElementById('sex').value;
    document.getElementById('pdfDemographics').innerText = `${age} Yrs / ${sex}`;

    // 3. Populate Lab Results Table
    document.getElementById('pResT3').innerText = document.getElementById('t3').value;
    document.getElementById('pResT4').innerText = document.getElementById('tt4').value;
    document.getElementById('pResTSH').innerText = document.getElementById('tsh').value;
    document.getElementById('pResT4U').innerText = document.getElementById('t4u').value;
    document.getElementById('pResFTI').innerText = document.getElementById('fti').value;

    // 4. Populate Interpretation
    const risk = lastResultData.risk;
    document.getElementById('pRiskLevel').innerText = `${risk.category.toUpperCase()} RISK (Score: ${risk.score})`;

    // Clean up summary HTML tags for text insertion
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = lastResultData.summary;
    const cleanSummary = tempDiv.innerText || tempDiv.textContent;

    // We can try to extract specific sentences for "Doctor's Summary" to match the table format
    // For now, we put the full summary
    document.getElementById('pDocSummary').innerHTML = lastResultData.summary;
    document.getElementById('pReasoning').innerText = lastResultData.reasoning;

    // 5. Generate PDF
    const element = document.getElementById('pdf-template');

    const opt = {
        margin: 0,
        filename: `Thyroid_Report_${document.getElementById('age').value}_${document.getElementById('sex').value}.pdf`,
        image: { type: 'jpeg', quality: 1.0 },
        html2canvas: { scale: 2, useCORS: true, scrollY: 0 },
        jsPDF: { unit: 'in', format: 'a4', orientation: 'portrait' }
    };

    element.style.display = 'block';

    html2pdf().from(element).set(opt).save().then(() => {
        element.style.display = 'none';
        const btn = document.querySelector('.download-btn');
        if (btn) btn.innerHTML = '<span class="icon">📄</span> Download Formal Report (PDF)';
    });
}
