from __future__ import annotations


PROHIBITED_CLAIMS = [
    "production-ready",
    "confirmed compromise",
    "confirmed attack",
    "actor attribution",
    "full TGN/TGAT",
    "SIEM replacement",
    "SOAR replacement",
    "autonomous blocking",
    "guaranteed detection",
]


def safe_blocks() -> dict[str, str]:
    return {
        "one_sentence_summary_tr": "Cyber TGNN AI, güvenlik telemetrisini graph-temporal ilişkilere dönüştüren ve SOC analistleri için karar destek çıktıları üreten savunma odaklı bir MVP/demo projesidir.",
        "one_sentence_summary_en": "Cyber TGNN AI is a defensive MVP/demo that transforms exported security telemetry into graph-temporal analyst-support outputs.",
        "problem_statement_tr": "Güvenlik kayıtları farklı araçlardan parçalı biçimde gelir; ilişkileri, zamanlamayı ve belirsizliği birlikte değerlendirmek zordur.",
        "problem_statement_en": "Security logs arrive from fragmented tools, making entity relationships, event timing, and uncertainty difficult to review together.",
        "solution_summary_tr": "Proje, logları standartlaştırır, anonimleştirir, graph-temporal yapılar üretir ve sonuçları gölge modda incelenebilir karar kartlarına dönüştürür.",
        "solution_summary_en": "The project standardizes and anonymizes logs, builds graph-temporal representations, and turns outputs into shadow-mode decision cards.",
        "non_claims_tr": "Sistem üretim hazır değildir; APT tespiti, doğrulanmış ihlal, aktör atfı, SIEM/SOAR yerine geçme veya otomatik engelleme iddiası taşımaz.",
        "non_claims_en": "The system is not production-ready and does not claim APT detection, confirmed compromise, actor attribution, SIEM/SOAR replacement, or automated blocking.",
        "technical_contribution_tr": "Teknik katkı, çok kaynaklı telemetri adaptasyonu, graph-temporal temsil, aday davranış zinciri analizi, karar yönlendirici ve claim-control/release denetimini uçtan uca bir MVP içinde birleştirmesidir.",
        "technical_contribution_en": "The technical contribution is an end-to-end MVP combining multi-source telemetry adaptation, graph-temporal representation, candidate behavior-chain analysis, decision routing, and claim-control release auditing.",
        "limitations_tr": "Mevcut sonuçlar kontrollü/sentetik örnekler, sınırlı pilot paketleri ve yerel benchmark çıktılarıyla sınırlıdır; gerçek saha doğrulaması gereklidir.",
        "limitations_en": "Current results are limited to controlled/synthetic examples, limited pilot packs, and local benchmark outputs; real-world validation is still required.",
        "future_work_tr": "Gelecek çalışma; gerçek pilot export doğrulaması, daha geniş benchmarklar, analist geri bildirimi, Docker doğrulaması ve gerekçeli ise kanonik TGN/TGAT deneylerini kapsar.",
        "future_work_en": "Future work includes real pilot-export validation, larger benchmarks, analyst feedback, Docker validation, and canonical TGN/TGAT experiments only if justified.",
    }


def audit_claim_safe_text(documents: dict[str, str]) -> dict[str, object]:
    findings = []
    for name, text in documents.items():
        lower = text.lower()
        for claim in PROHIBITED_CLAIMS:
            claim_lower = claim.lower()
            index = lower.find(claim_lower)
            if index == -1:
                continue
            context = lower[max(0, index - 80) : index + len(claim_lower) + 80]
            if not _safe_context(context):
                findings.append({"document": name, "claim": claim, "context": context})
    return {"status": "pass" if not findings else "fail", "finding_count": len(findings), "findings": findings}


def _safe_context(context: str) -> bool:
    return any(marker in context for marker in ["not ", "does not", "do not", "değildir", "iddiası taşımaz", "no "])

