import json
import csv
import statistics
import math
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

# --- Configuration ---
CSV_PATH = r"C:\Users\nithi\Downloads\Thyroid_Data.csv"

# --- Data Models ---
@dataclass
class PatientData:
    age: int
    sex: str
    tsh: float
    t3: float
    tt4: float
    t4u: float
    fti: float
    # History/Conditions
    on_thyroxine: bool
    on_antithyroid_meds: bool
    sick: bool
    pregnant: bool
    thyroid_surgery: bool
    i131_treatment: bool
    query_hypothyroid: bool
    query_hyperthyroid: bool
    lithium: bool
    goitre: bool
    tumor: bool
    hypopituitary: bool
    psych: bool

@dataclass
class RiskOutput:
    score: float
    category: str
    confidence: str
    signals: List[str]
    uncertainty: List[str]
    data_context: Dict[str, Any]

@dataclass
class Evidence:
    excerpt: str
    source: str
    section: str
    confidence: str

@dataclass
class RetrievalOutput:
    evidence: List[Evidence]

# --- Utilities ---
def to_dict(obj):
    if hasattr(obj, "__dict__"):
        return {k: to_dict(v) for k, v in obj.__dict__.items()}
    elif isinstance(obj, list):
        return [to_dict(i) for i in obj]
    else:
        return obj

class ThyroidDataLoader:
    def __init__(self, filepath):
        self.filepath = filepath
        self.stats = {}
        self.columns_to_stat = ['TSH', 'T3', 'TT4', 'T4U', 'FTI']
        self.loaded = False
        self._load_data()

    def _load_data(self):
        data_store = {col: [] for col in self.columns_to_stat}
        
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    for col in self.columns_to_stat:
                        try:
                            val = row.get(col, '?')
                            if val != '?':
                                data_store[col].append(float(val))
                        except ValueError:
                            pass
            
            # Calculate stats for each column
            for col, values in data_store.items():
                if values:
                    sorted_vals = sorted(values)
                    self.stats[col] = {
                        "mean": statistics.mean(values),
                        "std": statistics.stdev(values),
                        "p95": sorted_vals[int(len(values)*0.95)],
                        "p05": sorted_vals[int(len(values)*0.05)],
                        "min": sorted_vals[0],
                        "max": sorted_vals[-1]
                    }
                else:
                    # Fallback defaults if CSV is empty for a col
                    self.stats[col] = {"mean": 0, "std": 1, "p95": 10, "p05": 0}

            self.loaded = True
            print("Comprehensive CSV Data Loaded.")
            print(f"Stats Keys: {self.stats.keys()}")

        except Exception as e:
            print(f"Error loading CSV: {e}")

    def get_z_score(self, col, value):
        if col not in self.stats or self.stats[col]['std'] == 0:
            return 0
        return round((value - self.stats[col]['mean']) / self.stats[col]['std'], 2)

    def get_percentile_status(self, col, value):
        if col not in self.stats:
            return "Unknown"
        if value > self.stats[col]['p95']: return "Elevated"
        if value < self.stats[col]['p05']: return "Low"
        return "Normal"

dataset = ThyroidDataLoader(CSV_PATH)

# --- Agent 1: Risk Scoring ---
class RiskScoringAgent:
    def execute(self, p: PatientData) -> RiskOutput:
        signals = []
        score = 0.1
        category = "Low"
        context = {}

        # 1. Analyze Biomarkers
        biomarkers = {
            'TSH': p.tsh, 'T3': p.t3, 'TT4': p.tt4, 
            'T4U': p.t4u, 'FTI': p.fti
        }
        
        for name, val in biomarkers.items():
            status = dataset.get_percentile_status(name, val)
            z = dataset.get_z_score(name, val)
            context[f"{name}_z"] = z
            context[f"{name}_status"] = status
            
            if status == "Elevated":
                if name == "TSH": 
                    score += 0.4 
                    signals.append(f"TSH: Elevated ({val})")
                elif name in ["TT4", "FTI"]: 
                    score += 0.3 # Hyper risk
                    signals.append(f"{name}: Elevated ({val})")
            elif status == "Low":
                if name == "TSH": # Hyper risk
                    score += 0.2
                    signals.append(f"TSH: Low ({val})")
                elif name in ["TT4", "FTI"]: 
                    score += 0.4 # Hypo risk
                    signals.append(f"{name}: Low ({val})")

        # 2. Analyze History
        if p.on_thyroxine: signals.append("History: On Thyroxine")
        if p.on_antithyroid_meds: signals.append("History: On Antithyroid Meds")
        if p.sick: signals.append("Status: Sick")
        if p.pregnant: signals.append("Status: Pregnant")
        if p.goitre: 
            score += 0.2
            signals.append("Physical: Goitre Observed")
        if p.tumor: 
            score += 0.3
            signals.append("History: Tumor")

        # 3. Categorize
        if score > 0.8: category = "High"
        elif score > 0.4: category = "Medium"

        return RiskOutput(
            score=round(score, 2),
            category=category,
            confidence="High",
            signals=signals,
            uncertainty=[],
            data_context=context
        )

# --- Agent 2: Knowledge ---
class MedicalKnowledgeAgent:
    def execute(self, risk_output: RiskOutput) -> RetrievalOutput:
        query = " ".join(risk_output.signals)
        evidence = []
        
        if "TSH: Elevated" in query and ("TT4: Low" in query or "FTI: Low" in query):
             evidence.append(Evidence(
                excerpt="Hypothyroidism: Defined by TSH > 4.5 mIU/L and low Free T4. Common in older women.",
                source="ATA Guidelines 2014",
                section="Diagnosis",
                confidence="High"
            ))
        if "TSH: Low" in query and ("TT4: Elevated" in query or "FTI: Elevated" in query):
             evidence.append(Evidence(
                excerpt="Hyperthyroidism: Suppressed TSH and elevated T4/T3. Graves' disease is a common cause.",
                source="ATA Hyperthyroidism Guidelines",
                section="Diagnosis",
                confidence="High"
            ))
        if "Goitre" in query:
             evidence.append(Evidence(
                excerpt="Goitre: Enlargement of thyroid gland. Indication for ultrasound.",
                source="Clinical Practice",
                section="Physical Exam",
                confidence="Medium"
            ))
        if not evidence:
            evidence.append(Evidence(
                excerpt="Routine screening TSH is recommended every 5 years for adults > 35.",
                source="ATA Screening Guidelines",
                section="Screening",
                confidence="Low"
            ))
            
        return RetrievalOutput(evidence=evidence)

# --- Agent 3: Reasoning ---
class ReasoningAgent:
    def execute(self, risk: RiskOutput, content: RetrievalOutput) -> str:
        ctx = risk.data_context
        text = f"The patient presents with specific biochemical markers compared to the dataset (N=~3772).\n\n"
        
        # Analyze TSH/T4 relationship
        tsh_status = ctx.get('TSH_status', 'Normal')
        ft4_status = ctx.get('FTI_status', 'Normal')
        
        if tsh_status == "Elevated" and ft4_status == "Low":
            text += "**Primary Hypothyroidism Pattern**: The deviation of TSH (High) and FTI/TT4 (Low) is the classic feedback loop failure of the thyroid gland.\n"
        elif tsh_status == "Low" and ft4_status == "Elevated":
            text += "**Primary Hyperthyroidism Pattern**: Suppressed TSH with high output of thyroid hormone indicates autonomous gland function.\n"
        elif tsh_status == "Normal" and ft4_status == "Normal":
            text += "**Euthyroid State**: Key biomarkers are within population norms.\n"
        else:
            text += f"**Complex/Subclinical Pattern**: TSH is {tsh_status} while FTI is {ft4_status}.\n"
            
        if "History: On Thyroxine" in risk.signals:
            text += "Patient is currently on Thyroxine, which implies treated hypothyroidism. Levels should be interpreted as therapeutic monitoring.\n"
            
        return text

# --- Agent 4: Summary ---
class SummaryAgent:
    def execute(self, reasoning: str, evidence: RetrievalOutput, risk: RiskOutput) -> str:
        # Structured for the frontend to parse easily
        return f"""
<div class="summary-section">
    <h4>Doctor Summary</h4>
    <p><strong>Assessment:</strong> {risk.category} Risk. {reasoning.split(':')[0]}.</p>
    <p><strong>Key Signals:</strong> {', '.join(risk.signals[:3])}</p>
    <p><strong>Recommendation:</strong> Correlate with clinical symptoms. {'Adjust dosage if on meds.' if 'History: On Thyroxine' in risk.signals else 'Confirm with repeat labs.'}</p>
</div>
<div class="summary-section">
    <h4>Patient Summary</h4>
    <p>We analyzed your thyroid health markers. Your results place you in the <strong>{risk.category} Risk</strong> category.</p>
    <p>{'Your thyroid levels appear to be out of balance.' if risk.category != 'Low' else 'Your thyroid levels appear consistent with the healthy population.'}</p>
    <p class="reassurance">Please consult your healthcare provider for interpretation.</p>
</div>
"""

# --- Pipeline ---
def run_pipeline(data: PatientData):
    a1 = RiskScoringAgent()
    a2 = MedicalKnowledgeAgent()
    a3 = ReasoningAgent()
    a4 = SummaryAgent()

    risk = a1.execute(data)
    evidence = a2.execute(risk)
    reasoning = a3.execute(risk, evidence)
    summary = a4.execute(reasoning, evidence, risk)
    
    return {
        "risk": to_dict(risk),
        "evidence": to_dict(evidence),
        "reasoning": reasoning,
        "summary": summary
    }
