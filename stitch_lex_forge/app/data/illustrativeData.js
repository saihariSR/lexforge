/**
 * Illustrative Demonstration Data for LexForge Phase 1 Frontend.
 * IMPORTANT: All numbers, excerpts, hashes, and records below are illustrative
 * sample UI placeholders from the approved Stitch visual designs. They are NOT
 * corpus-verified statutory findings or legal advice.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  const SCREENS = [
    {
      id: 'dashboard',
      route: '/dashboard',
      navLabel: 'Dashboard',
      pageTitle: 'Compliance Engineering Dashboard',
      icon: 'dashboard',
      originalRef: 'lexforge_dashboard/code.html',
    },
    {
      id: 'new-analysis',
      route: '/new-analysis',
      navLabel: 'New Analysis',
      pageTitle: 'New Compliance Analysis',
      icon: 'add_circle',
      originalRef: 'lexforge_new_analysis/code.html',
    },
    {
      id: 'regulatory-mapping',
      route: '/regulatory-mapping',
      navLabel: 'Regulatory Mapping',
      pageTitle: 'Regulatory Mapping & Evidence',
      icon: 'account_balance',
      originalRef: 'lexforge_regulatory_mapping/code.html',
    },
    {
      id: 'conflict-matrix',
      route: '/conflict-matrix',
      navLabel: 'Conflict Matrix',
      pageTitle: 'Cross-Jurisdictional Conflict Matrix',
      icon: 'compare_arrows',
      badgeCount: 4,
      originalRef: 'lexforge_conflict_matrix/code.html',
    },
    {
      id: 'compliance-architecture',
      route: '/compliance-architecture',
      navLabel: 'Compliance Architecture',
      pageTitle: 'Compliance Technical Architecture',
      icon: 'hub',
      originalRef: 'lexforge_compliance_architecture/code.html',
    },
    {
      id: 'policy-specification',
      route: '/policy-specification',
      navLabel: 'Policy Specification',
      pageTitle: 'Compliance Policy Specification',
      icon: 'description',
      originalRef: 'lexforge_policy_specification/code.html',
    },
    {
      id: 'amendment-simulator',
      route: '/amendment-simulator',
      navLabel: 'Amendment Simulator',
      pageTitle: 'Regulatory Amendment Simulator',
      icon: 'science',
      originalRef: 'lexforge_amendment_simulator/code.html',
    },
    {
      id: 'evidence-validation',
      route: '/evidence-validation',
      navLabel: 'Evidence Validation',
      pageTitle: 'Evidence Validation',
      icon: 'fact_check',
      originalRef: 'lexforge_evidence_validation/code.html',
    },
  ];

  const MATTERS = [
    {
      id: 'LF-2026-084',
      shortName: 'Biometric Fraud Telemetry',
      fullName: 'Biometric Fraud Telemetry v2.4',
      jurisdictions: 'EU, CN, US-CA',
      statusLabel: '4 Critical (Sample)',
      statusTone: 'error',
      updated: '2026-12-03',
      summary:
        'Illustrative scenario: 4 sample cross-border conflicts modeled between EU AI Act Art. 5, GDPR Art. 9, and China PIPL Art. 28 localization mandates.',
    },
    {
      id: 'LF-2026-081',
      shortName: 'LLM Ticket Summarizer',
      fullName: 'LLM Support Ticket Summarizer',
      jurisdictions: 'EU, UK, US-CA',
      statusLabel: '2 Conditional (Sample)',
      statusTone: 'warning',
      updated: '2026-11-29',
      summary:
        'Illustrative scenario: Automated support summarization with PII redaction checks across EU, UK, and California rules.',
    },
    {
      id: 'LF-2026-079',
      shortName: 'Payroll Ledger Sync',
      fullName: 'Regional Payroll Ledger Sync',
      jurisdictions: 'EU, SG, BR',
      statusLabel: 'Mitigated (Sample)',
      statusTone: 'success',
      updated: '2026-11-24',
      summary:
        'Illustrative scenario: Employee PII transfers modeled under regional storage partitioning and tokenization controls.',
    },
    {
      id: 'LF-2026-075',
      shortName: 'Credit Risk Scoring',
      fullName: 'Automated Credit Risk Scoring',
      jurisdictions: 'EU, US-NY, UK',
      statusLabel: 'Mitigated (Sample)',
      statusTone: 'success',
      updated: '2026-11-18',
      summary:
        'Illustrative scenario: Explainability and human-oversight gates modeled for automated scoring pipelines.',
    },
  ];

  const DASHBOARD_DATA = {
    kpis: [
      {
        label: 'Sample Analyses',
        value: '128',
        subtext: '+12 this quarter (Illustrative)',
        subtextClass: 'text-success',
        icon: 'analytics',
        iconClass: 'text-primary',
        titleToken: 'title-md',
      },
      {
        label: 'Sample Frameworks',
        value: '14',
        subtext: 'EU, US, UK, APAC, LATAM (Demo)',
        subtextClass: 'text-on-surface-variant',
        icon: 'account_balance',
        iconClass: 'text-info',
        titleToken: 'label-lg',
      },
      {
        label: 'Sample Conflicts',
        value: '19',
        subtext: '4 critical cross-border demo blocks',
        subtextClass: 'text-error',
        icon: 'warning',
        iconClass: 'text-warning',
        titleToken: 'title-md',
      },
      {
        label: 'Sample Citations (Unverified)',
        value: '342',
        subtext: '98.4% demo metric — not corpus-checked',
        subtextClass: 'text-on-surface-variant',
        icon: 'verified',
        iconClass: 'text-success',
        titleToken: 'title-md',
      },
    ],
    frameworkCoverage: [
      { name: 'EU GDPR & AI Act (Illustrative)', pct: 92, label: '92% Mitigated', textTone: 'text-primary', barTone: 'bg-primary-container' },
      { name: 'China PIPL & DSL (Illustrative)', pct: 68, label: '68% Mitigated', textTone: 'text-warning', barTone: 'bg-warning' },
      { name: 'California CCPA / CPRA (Illustrative)', pct: 96, label: '96% Mitigated', textTone: 'text-success', barTone: 'bg-success' },
      { name: 'UK GDPR & Online Safety (Illustrative)', pct: 88, label: '88% Mitigated', textTone: 'text-primary', barTone: 'bg-secondary' },
    ],
    donutBreakdown: [
      { label: 'Mitigated (109 — Sample)', dotClass: 'bg-primary-container' },
      { label: 'Conditional (15 — Sample)', dotClass: 'bg-warning' },
      { label: 'Blocked (4 — Sample)', dotClass: 'bg-error' },
    ],
  };

  const JURISDICTIONS = [
    { id: 'eu', label: 'European Union (EEA)', defaultChecked: true },
    { id: 'us-ca', label: 'United States (California)', defaultChecked: true },
    { id: 'cn', label: 'Mainland China', defaultChecked: true },
    { id: 'uk', label: 'United Kingdom', defaultChecked: true },
    { id: 'sg', label: 'Singapore', defaultChecked: false },
    { id: 'br', label: 'Brazil (LGPD)', defaultChecked: false },
  ];

  const FRAMEWORKS = [
    { id: 'gdpr', label: 'EU GDPR (2016/679)', tag: 'Privacy', tagClass: 'text-primary', defaultChecked: true },
    { id: 'ai-act', label: 'EU AI Act (2024/1689)', tag: 'AI Risk', tagClass: 'text-primary', defaultChecked: true },
    { id: 'pipl', label: 'China PIPL & DSL', tag: 'Residency', tagClass: 'text-warning', defaultChecked: true },
    { id: 'ccpa', label: 'CCPA / CPRA (Cal. Civ. Code)', tag: 'Consumer', tagClass: 'text-primary', defaultChecked: true },
  ];

  const EXAMPLE_SCENARIOS = [
    {
      id: 'biometric-telemetry',
      title: 'Biometric Fraud Telemetry',
      badge: 'Active Demo',
      featureName: 'Global Biometric Fraud Telemetry v2.4',
      description:
        'Real-time behavioral biometric and facial liveness scoring during enterprise SSO authentication. Raw biometric vectors and device telemetry are streamed from EU, UK, California, and Mainland China edge nodes to a centralized US-East ML inference cluster, retained for 365 days for model retraining and fraud dispute audits.',
      summary: 'Cross-border biometric vector streaming to US-East with 365-day ML retention.',
      jurisdictions: ['eu', 'us-ca', 'cn', 'uk'],
      frameworks: ['gdpr', 'ai-act', 'pipl', 'ccpa'],
    },
    {
      id: 'clinical-triage',
      title: 'AI Clinical Triage Assistant',
      badge: 'Sample',
      featureName: 'AI Clinical Triage Assistant',
      description:
        'Automated patient symptom intake and urgency routing using multimodal LLMs hosted in EU-West, integrating EHR records across EU and US-NY hospital networks.',
      summary: 'High-risk AI Act medical triage + GDPR Art. 9 health data + HIPAA (Illustrative).',
      jurisdictions: ['eu', 'us-ca', 'uk'],
      frameworks: ['gdpr', 'ai-act'],
    },
    {
      id: 'payroll-sync',
      title: 'Cross-Border Payroll Sync',
      badge: 'Sample',
      featureName: 'Cross-Border Payroll Sync',
      description:
        'Unified employee compensation and tax ledger syncing personal identifiers between Singapore, EU, and Brazil subsidiaries with automated anomaly alerts.',
      summary: 'Employee PII transfers under GDPR SCCs, LGPD, and Singapore PDPA (Illustrative).',
      jurisdictions: ['eu', 'sg', 'br'],
      frameworks: ['gdpr'],
    },
  ];

  const REGULATORY_MAPPING_DATA = {
    summaryCards: [
      {
        id: 'gdpr',
        code: 'EU-2016/679 (Sample)',
        triggers: '3 Sample Triggers',
        badgeClass: 'bg-error-container text-on-error-container',
        codeClass: 'text-primary',
        title: 'EU GDPR (Illustrative)',
        detail: 'Art. 9(1) Biometrics, Art. 44 Cross-Border Transfers',
      },
      {
        id: 'ai-act',
        code: 'EU-2024/1689 (Sample)',
        triggers: '2 Sample Triggers',
        badgeClass: 'bg-warning-container text-on-warning-container',
        codeClass: 'text-info',
        title: 'EU AI Act (Illustrative)',
        detail: 'Art. 5 Prohibited Biometrics, Annex III High-Risk',
      },
      {
        id: 'pipl',
        code: 'CN-PIPL-2021 (Sample)',
        triggers: '2 Sample Triggers',
        badgeClass: 'bg-error-container text-on-error-container',
        codeClass: 'text-warning',
        title: 'China PIPL (Illustrative)',
        detail: 'Art. 28 Sensitive Data, Art. 38 Localization',
      },
    ],
    evidenceCards: [
      {
        frameworkId: 'gdpr',
        badge: 'GDPR Art. 9(1) & Art. 44',
        badgeColor: 'text-primary',
        title: 'Special Category Biometric Processing & Transfer',
        tag: 'Illustrative Sample Excerpt (Unverified)',
        quote:
          '"Processing of personal data revealing racial or ethnic origin... genetic data, biometric data for the purpose of uniquely identifying a natural person... shall be prohibited." — Art. 9(1) [Illustrative Sample]',
        source: 'Sample Placeholder: Regulation (EU) 2016/679 (Illustrative — Not Corpus-Verified)',
        explanation:
          'Streaming raw facial liveness vectors from EEA edge nodes to a US-East cluster is modeled here as triggering Art. 9(1) biometric restrictions and Art. 44 transfer safeguards, requiring explicit consent or EU-localized inference.',
        docHash: 'Demo Hash: sha256:9f4a...c81e (Illustrative)',
      },
      {
        frameworkId: 'pipl',
        badge: 'PIPL Art. 28 & Art. 38',
        badgeColor: 'text-warning',
        title: 'Cross-Border Biometric Export & CAC Security Assessment',
        tag: 'Illustrative Sample Excerpt (Unverified)',
        quote:
          '"Where a personal information processor truly needs to provide personal information outside the territory of the PRC... it shall pass a security assessment organized by the State cyberspace administration." — Art. 38(1) [Illustrative Sample]',
        source: 'Sample Placeholder: Personal Information Protection Law of the PRC (Illustrative — Not Corpus-Verified)',
        explanation:
          'Biometric vectors are modeled as sensitive personal information under Art. 28. Continuous streaming to US-East without local PRC storage and CAC assessment conflicts with Art. 38 localization rules in this sample scenario.',
        docHash: 'Demo Hash: sha256:4b12...e309 (Illustrative)',
      },
      {
        frameworkId: 'ai-act',
        badge: 'EU AI Act Art. 5 & Art. 14',
        badgeColor: 'text-info',
        title: 'Biometric Categorization & Human Oversight Gates',
        tag: 'Illustrative Sample Excerpt (Unverified)',
        quote:
          '"High-risk AI systems shall be designed and developed in such a way... that they can be effectively overseen by natural persons during the period in which they are in use." — Art. 14(1) [Illustrative Sample]',
        source: 'Sample Placeholder: EU AI Act 2024/1689 (Illustrative — Not Corpus-Verified)',
        explanation:
          'Automated SSO lockouts driven by biometric scoring require human-in-the-loop review capabilities and clear attribution logging in this illustrative compliance model.',
        docHash: 'Demo Hash: sha256:7d81...a204 (Illustrative)',
      },
    ],
  };

  const CONFLICTS = [
    {
      id: 'CNF-01',
      severity: 'critical',
      severityLabel: 'Direct Conflict (Critical — Sample)',
      title: 'Centralized US Telemetry vs. Regional Residency & Erasure',
      leftClause: 'EU GDPR Art. 17 & Art. 44',
      leftClass: 'text-primary',
      leftRegion: 'EEA Obligation (Sample)',
      leftText:
        'Prohibits unapproved third-country transfers of biometric identifiers and mandates immediate erasure upon withdrawal of consent.',
      rightClause: 'China PIPL Art. 38 & US Fraud Audit',
      rightClass: 'text-warning',
      rightRegion: 'PRC / US Obligation (Sample)',
      rightText:
        'PRC mandates domestic storage of sensitive biometric vectors, while US FinCEN fraud audit rules require 365-day centralized retention.',
      explanation:
        'A single US-East cluster cannot simultaneously satisfy PRC domestic residency, EU Art. 17 erasure, and US 365-day immutable audit retention on raw biometric payloads.',
      resolution:
        'Deploy regional inference & vector vaults (EU-Central, CN-Shanghai, US-East) and export only irreversible cryptographic risk scores (HMAC-SHA256) to the global fraud ledger.',
      hasExplanationGrid: true,
    },
    {
      id: 'CNF-02',
      severity: 'conditional',
      severityLabel: 'Conditional Overlap (Sample)',
      title: 'Automated SSO Blocking vs. Explainability & Opt-Out',
      leftClause: 'EU AI Act Art. 14 & GDPR Art. 22',
      leftClass: 'text-primary',
      leftRegion: 'Human Oversight (Sample)',
      leftText:
        'Requires human-in-the-loop review and meaningful logic explanation for automated access denials.',
      rightClause: 'CCPA / CPRA §1798.135',
      rightClass: 'text-info',
      rightRegion: 'Automated Decisioning (Sample)',
      rightText:
        'Grants California consumers the right to opt out of automated profiling unless strictly necessary for security.',
      explanation: '',
      resolution:
        'Route scores above 0.85 to step-up MFA challenge instead of hard lockouts, and log feature-attribution reasons in an immutable regional audit stream for human review.',
      hasExplanationGrid: false,
    },
  ];

  const ARCHITECTURE_DATA = {
    vaults: [
      {
        id: 'eu-vault',
        name: 'EU-Central Vault',
        clause: 'GDPR Art. 9 & 44 (Sample)',
        borderClass: 'border-primary',
        textClass: 'text-primary',
        detail: 'Stores EEA facial liveness templates strictly within Frankfurt enclave; blocks cross-border raw egress.',
      },
      {
        id: 'cn-vault',
        name: 'CN-Shanghai Vault',
        clause: 'PIPL Art. 28 & 38 (Sample)',
        borderClass: 'border-warning',
        textClass: 'text-warning',
        detail: 'Isolates PRC biometric vectors locally to respect domestic residency boundaries prior to risk scoring.',
      },
      {
        id: 'us-vault',
        name: 'US-West Vault',
        clause: 'CCPA / CPRA (Sample)',
        borderClass: 'border-info',
        textClass: 'text-info',
        detail: 'Processes California user signals with automated profiling opt-out flags respected at inference time.',
      },
    ],
    securityGates: [
      {
        id: 'kms',
        name: 'BYOK Regional KMS',
        icon: 'enhanced_encryption',
        iconClass: 'text-primary',
        borderClass: 'border-primary',
        summary: 'AES-256-GCM envelope keys pinned to regional HSMs; crypto-shredding for Art. 17 erasure.',
      },
      {
        id: 'abac',
        name: 'ABAC Policy Engine',
        icon: 'admin_panel_settings',
        iconClass: 'text-success',
        borderClass: 'border-outline-variant',
        summary: 'Blocks raw biometric egress; exports only anonymized HMAC risk scores.',
      },
    ],
    auditControl: {
      id: 'audit-ledger',
      name: 'Immutable Audit Ledger',
      clause: '365-Day Retention (Tokenized)',
      summary:
        'WORM-locked append-only log of model decisions, human-in-the-loop overrides, and erasure proofs.',
    },
    components: [
      {
        id: 'eu-vault',
        refs: 'GDPR Art. 44 · PIPL Art. 38 (Sample)',
        refClass: 'text-primary',
        title: 'Regional Storage Partitioning',
        description:
          'Keeps raw biometric vectors inside EU-Central, CN-Shanghai, and US-West enclaves. Eliminates cross-border raw PII transfers while allowing federated model weight updates.',
      },
      {
        id: 'abac',
        refs: 'EU AI Act Art. 14 · CPRA (Sample)',
        refClass: 'text-info',
        title: 'Attribute-Based Access Control (ABAC)',
        description:
          'Enforces strict purpose-limitation claims on every API token. Prevents US-East fraud analysts from querying EEA or PRC raw vectors and enforces human review for high-risk locks.',
      },
      {
        id: 'kms',
        refs: 'GDPR Art. 17 · Art. 32 (Sample)',
        refClass: 'text-success',
        title: 'Regional KMS & Crypto-Shredding',
        description:
          "Each subject's biometric vector is encrypted with a per-user DEK wrapped by a regional HSM. Erasure requests destroy the DEK, rendering backups unreadable without breaking audit integrity.",
      },
      {
        id: 'audit-ledger',
        refs: 'FinCEN · AI Act Art. 12 (Sample)',
        refClass: 'text-warning',
        title: 'Tamper-Evident Audit Logging',
        description:
          'Records SHA-256 hash chains of risk scores, SHAP explainability factors, and consent timestamps for 365 days without storing underlying biometric identifiers.',
      },
    ],
  };

  const POLICY_DATA = {
    policyId: 'POL-LF-2026-084',
    statusBadge: 'Draft Engineering Spec (Illustrative)',
    title: 'Biometric Fraud Telemetry — Cross-Border Control Policy',
    technicalRequirements: [
      {
        id: 'REQ-TECH-01',
        status: 'Enforced in Architecture (Sample)',
        text: "All raw facial liveness vectors MUST be processed and stored exclusively within the data subject's home jurisdiction vault (EU-Central, CN-Shanghai, US-West).",
      },
      {
        id: 'REQ-TECH-02',
        status: 'Enforced in Architecture (Sample)',
        text: 'Cross-border telemetry payloads MUST be stripped of biometric templates and replaced with irreversible HMAC-SHA256 risk scores.',
      },
    ],
    rightsProtections: [
      {
        title: 'Right to Erasure & Crypto-Shredding (GDPR Art. 17 — Sample)',
        text: 'Subject deletion requests must revoke the regional KMS Data Encryption Key within 24 hours, rendering all vector backups permanently unrecoverable.',
      },
      {
        title: 'Automated Decision Opt-Out & Human Review (AI Act Art. 14 / CPRA — Sample)',
        text: 'SSO denials triggered by scores > 0.85 must present an alternate MFA path and route contested blocks to a human compliance reviewer within 4 hours.',
      },
    ],
    evidenceReferences: [
      {
        clause: 'EU GDPR Art. 9(1), 17, 44',
        tone: 'text-primary',
        note: 'Biometric special category & transfer rules (Illustrative)',
      },
      {
        clause: 'China PIPL Art. 28, 38',
        tone: 'text-warning',
        note: 'Sensitive data localization & CAC assessment (Illustrative)',
      },
      {
        clause: 'EU AI Act Art. 12, 14',
        tone: 'text-info',
        note: 'High-risk logging & human oversight (Illustrative)',
      },
      {
        clause: 'CCPA / CPRA §1798.135',
        tone: 'text-success',
        note: 'Automated profiling opt-out rights (Illustrative)',
      },
    ],
  };

  const AMENDMENT_SIMULATIONS = [
    {
      id: 'eu-biometric-ban',
      label: 'EU AI Act On-Device Liveness Mandate',
      clause:
        'HYPOTHETICAL EU AI ACT AMENDMENT (Art. 5.1-bis): Prohibits real-time biometric liveness scoring for enterprise SSO authentication unless model inference occurs on-device with zero cloud vector persistence.',
      previousRequirement:
        'EU-Central cloud vault inference permitted under GDPR Art. 9(2)(a) explicit consent with regional HSM encryption and 24-hour crypto-shredding.',
      updatedRequirement:
        'Cloud-side biometric vector inference is prohibited in EEA. Inference MUST execute locally on-device (WebAuthn / Secure Enclave) with zero cloud vector storage.',
      badgeLabel: 'Breaking Change (Simulated)',
      badgeClass: 'bg-error-container text-on-error-container',
      borderClass: 'border-error',
      affectedDecisions: [
        {
          name: 'EU-Central Biometric Vault',
          detail:
            'Must be decommissioned for EEA liveness vectors; migrate inference to client-side WebAssembly / Secure Enclave.',
          status: 'Redesign Required',
          statusClass: 'bg-error-container text-on-error-container',
          borderClass: 'border-error/50',
        },
        {
          name: 'Immutable Audit Ledger',
          detail: 'Retains tokenized risk scores; no schema breaking changes required.',
          status: 'Unaffected',
          statusClass: 'bg-success-container text-on-success-container',
          borderClass: 'border-outline-variant',
        },
      ],
      impactEffort: 'High',
      impactTone: 'text-error',
      impactSummary:
        'Impacts 1 regional vault, 2 ABAC policy gates, and client SSO SDK. Estimated 4-week migration to on-device liveness attestation (Illustrative).',
    },
    {
      id: 'retention-cap-30',
      label: '30-Day Telemetry Retention Cap',
      clause:
        'HYPOTHETICAL GLOBAL PRIVACY AMENDMENT: Caps retention of tokenized biometric risk audit logs at 30 days unless subject to an active fraud investigation hold.',
      previousRequirement:
        'Immutable Audit Ledger maintains tokenized risk scores and SHAP explainability metadata for 365 days across all regions.',
      updatedRequirement:
        'Standard tokenized risk audit logs MUST expire at 30 days via lifecycle policy; extended 365-day holds permitted only for flagged dispute tickets.',
      badgeLabel: 'Policy Adjustment (Simulated)',
      badgeClass: 'bg-warning-container text-on-warning-container',
      borderClass: 'border-warning',
      affectedDecisions: [
        {
          name: 'Immutable Audit Ledger',
          detail: 'Add 30-day TTL partition and separate dispute-hold bucket with legal hold tags.',
          status: 'Config Update',
          statusClass: 'bg-warning-container text-on-warning-container',
          borderClass: 'border-warning/50',
        },
        {
          name: 'BYOK Regional KMS',
          detail: 'Key rotation and crypto-shredding intervals remain compliant with no HSM changes.',
          status: 'Unaffected',
          statusClass: 'bg-success-container text-on-success-container',
          borderClass: 'border-outline-variant',
        },
      ],
      impactEffort: 'Medium',
      impactTone: 'text-warning',
      impactSummary:
        'Impacts 1 audit ledger lifecycle policy and FinCEN dispute-hold tagging. Estimated 1-week configuration rollout (Illustrative).',
    },
  ];

  const EVIDENCE_VALIDATION_DATA = {
    kpis: [
      {
        label: 'Sample Claims Modeled',
        value: '42',
        valueClass: 'text-on-surface',
        subtext: 'Across 4 illustrative frameworks',
        icon: 'fact_check',
        iconClass: 'text-primary',
      },
      {
        label: 'Demo: Matched State',
        value: '36',
        valueClass: 'text-success',
        subtext: 'Illustrative UI sample (not corpus-checked)',
        icon: 'verified',
        iconClass: 'text-success',
      },
      {
        label: 'Demo: Flagged / Unmatched',
        value: '6',
        valueClass: 'text-error',
        subtext: '4 sample rejected · 2 insufficient',
        icon: 'gpp_bad',
        iconClass: 'text-error',
      },
      {
        label: 'Demo: Rights Gate Status',
        value: '91%',
        valueClass: 'text-warning',
        subtext: 'Illustrative sample coverage metric',
        icon: 'shield_lock',
        iconClass: 'text-warning',
      },
    ],
    comparisonCards: [
      {
        source: 'Sample Doc EU-REG-A · Sec. 9(1)',
        sourceTone: 'text-primary',
        claimMeta: 'Claim ID: CLM-014 · Rights: Demo Protected',
        badge: 'Demo: Matched (Unverified)',
        badgeClass: 'bg-success-container text-on-success-container',
        badgeIcon: 'verified',
        quote:
          '"Processing of biometric identifiers for the purpose of uniquely identifying a natural person shall be prohibited absent explicit statutory derogation."',
        claimLabel: 'Generated Compliance Claim (Illustrative)',
        claimLabelClass: 'text-primary',
        claimText:
          'Facial liveness vectors used for SSO identification are prohibited by default unless regional explicit consent is captured prior to inference.',
        claimBorderClass: 'border-outline-variant',
      },
      {
        source: 'Sample Doc PRC-RES-B · Sec. 38(2)',
        sourceTone: 'text-warning',
        claimMeta: 'Claim ID: CLM-029 · Rights: Review Required',
        badge: 'Demo: Rejected (Mismatch)',
        badgeClass: 'bg-error-container text-on-error-container',
        badgeIcon: 'error',
        quote:
          '"Cross-border export of sensitive personal records requires prior security assessment by the competent regional authority."',
        claimLabel: 'Generated Claim (Illustrative Mismatch Flagged)',
        claimLabelClass: 'text-error',
        claimText:
          'Standard contractual clauses alone permit immediate export of raw PRC biometric templates without authority assessment.',
        claimBorderClass: 'border-error/50',
      },
    ],
    auditRows: [
      {
        id: 'CLM-014',
        source: 'Sample EU-REG-A · Sec. 9(1)',
        summary: 'Explicit consent gate for biometric SSO',
        match: '99.2% (Demo)',
        matchClass: 'text-success',
        statusKey: 'matched',
        statusLabel: 'Demo: Matched',
        statusClass: 'bg-success-container text-on-success-container',
        rights: 'Demo Protected',
        rightsClass: 'text-success',
      },
      {
        id: 'CLM-018',
        source: 'Sample EU-REG-A · Sec. 17(1)',
        summary: '24-hour KMS crypto-shredding erasure',
        match: '97.8% (Demo)',
        matchClass: 'text-success',
        statusKey: 'matched',
        statusLabel: 'Demo: Matched',
        statusClass: 'bg-success-container text-on-success-container',
        rights: 'Demo Protected',
        rightsClass: 'text-success',
      },
      {
        id: 'CLM-022',
        source: 'Sample US-CA-C · Sec. 1798.135',
        summary: 'Automated profiling opt-out fallback',
        match: '64.5% (Demo)',
        matchClass: 'text-warning',
        statusKey: 'insufficient',
        statusLabel: 'Demo: Insufficient',
        statusClass: 'bg-warning-container text-on-warning-container',
        rights: 'Review Required',
        rightsClass: 'text-warning',
      },
      {
        id: 'CLM-029',
        source: 'Sample PRC-RES-B · Sec. 38(2)',
        summary: 'SCC-only biometric export exemption',
        match: '21.0% (Demo)',
        matchClass: 'text-error',
        statusKey: 'rejected',
        statusLabel: 'Demo: Rejected',
        statusClass: 'bg-error-container text-on-error-container',
        rights: 'At Risk',
        rightsClass: 'text-error',
      },
      {
        id: 'CLM-031',
        source: 'Sample EU-AI-D · Sec. 14(3)',
        summary: 'Human-in-the-loop SSO lockout review',
        match: '95.4% (Demo)',
        matchClass: 'text-success',
        statusKey: 'matched',
        statusLabel: 'Demo: Matched',
        statusClass: 'bg-success-container text-on-success-container',
        rights: 'Demo Protected',
        rightsClass: 'text-success',
      },
    ],
  };

  LexForge.DATA = {
    SCREENS,
    MATTERS,
    DASHBOARD_DATA,
    JURISDICTIONS,
    FRAMEWORKS,
    EXAMPLE_SCENARIOS,
    REGULATORY_MAPPING_DATA,
    CONFLICTS,
    ARCHITECTURE_DATA,
    POLICY_DATA,
    AMENDMENT_SIMULATIONS,
    EVIDENCE_VALIDATION_DATA,
  };
})(window);
