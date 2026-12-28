# ZTF Classifier — Final Park Submission Package

**Record date:** 2026-12-28  
**Submission status:** The Project Owner confirms that the application was submitted and that the final DOCX and PPTX are the submitted versions. The defense/evaluation meeting is scheduled for Tuesday morning, 2026-12-29. This is an owner-reported status, not an independent Park receipt or acceptance result.

## Source files and integrity

The source archive was uploaded as `مدارک پذیرش پارک علم و فناوری.zip` and contains exactly two files:

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `کاربرگ پذیرش پارک علم و فناوری.docx` | 4,305,586 | `f78255e8a1431b72c76f4d790ffd41515512f5482fd6f0872287ba24060c3b82` |
| `پاورپوینت پذیرش پارک علم و فناوری - فیلم محصول.pptx` | 16,786,425 | `853e7506549efd92086678d2f6cc3b37f66bdd7d9baa17bb5d76d52a141dfceb` |

ZIP size: 20,546,984 bytes. ZIP SHA-256: `f1b4e469ab4b43f1de90924f6e7c0a16c08d710c939b0e289d580b1e16c69e41`.

The DOCX was parsed as 159 body paragraphs and 13 tables. Its header/footer carries form identifier AP-02-140503. Two footnotes define the executive role and the R&D/reverse-engineering methods. No comments, inline images, floating text boxes or endnotes were found. The PPTX contains 14 slides and an embedded product-demo video on slide 7. The video is 85.67 seconds, 1912×1074, HEVC video with an AAC track that contains silence. The visual sequence shows the desktop environment and product UI, including overview, provenance, workspaces, DR24 Explorer, experimental DR24 analysis, a light-curve plot, output details and settings. The video is within the stated two-minute limit. These hashes identify the reviewed uploaded bytes; the original DOCX/PPTX are not copied into the Git repository.

## Product and applicant identity

- Company: **پیشگامان نواندیش فناورگستر کیهان**
- Persian product title: **پلتفرم هوشمند تحلیل کلان‌داده‌های نجومی و کشف اجرام گذرای نادر با یادگیری ماشین**
- English title: **Intelligent Platform for Astronomical Big Data Analysis and Rare Transient Object Discovery Using Machine Learning**
- The company section of the presentation states a start/founding date of **1402/05/07**.
- The presentation identifies Saeed Memarzadeh as CEO and Ali Memarzadeh as Chair of the Board.
- The worksheet team table lists the same two people; a third row is blank. The full-time/part-time selection fields are not marked in the extracted table.

## Submitted product definition

The product is a specialist software platform for receiving, processing and analysing astronomical data; analysing light curves; extracting scientific features; classifying variable and transient objects; and identifying candidates for scientific follow-up.

The worksheet records Phase 0 architecture/planning as completed, followed by six months of development for the laboratory prototype. It states that Preview 6 is being prepared for completion, evaluation and Park delivery, with the first Stable Release as its target. This statement records the submitted application narrative; it does not independently establish a release, a test result or scientific acceptance.

## Applications stated in the worksheet

1. Intelligent analysis of astronomical data and light-curve classification.
2. Software support for optical sky monitoring and follow-up of optical changes and events.
3. Discovery of rare, transient, unusual and previously unknown candidates.
4. Prioritisation of observing candidates using model output, data quality, confidence and scientific importance.
5. Integration, standardisation and analysis of data from multiple astronomical surveys and catalogues.
6. Support for university and research work in astronomy and astrophysics.
7. Future potential for optical analysis related to space-environment monitoring and near-Earth-object studies. Security and passive-defence applications are described as possible future development, not as a current operational capability.
8. Specialist data-analysis, model-development, consulting and training services.
9. Software distribution through installable applications, analytical dashboards and APIs.

## Technical development and innovation

The worksheet identifies the following research and development areas:

- Quality control of incomplete, noisy and irregularly sampled observations.
- Scientific feature extraction from light curves.
- Cross-survey standardisation and object-identity matching with data provenance.
- ML classification with controls for class imbalance, distribution shift, overfitting and data leakage.
- Probability calibration, uncertainty estimation and abstention when evidence is insufficient.
- Anomaly detection and identification of candidates outside known classes.
- Explainability, including evaluation of SHAP.
- Independent scientific evaluation, generalisation and reproducibility.
- A lightweight, modular, secure and maintainable software architecture.

The stated innovation is an integrated and trust-oriented analysis framework. It aims to expose prediction confidence, uncertainty, anomaly indicators and prediction limitations in addition to class labels. Competitive advantage is to be measured through empirical comparison under consistent evaluation criteria. The worksheet states that no patent has been filed at this stage; protection of software and documentation and software registration are planned.

## Technical workflow and declared stack

The worksheet describes this workflow:

1. Acquire and manage public ZTF light curves, especially g and r bands.
2. Perform quality control, object-identity matching and preprocessing.
3. Engineer features and prepare datasets.
4. Train, compare and select ML models.
5. Estimate uncertainty, detect anomalies and explain results.
6. Perform scientific validation and preserve reproducibility.
7. Deliver the software architecture and product interfaces.
8. Explore future links to TESS, Gaia, Vera C. Rubin and LSST data, subject to separate standardisation and validation.

Declared technologies: Python; pandas; NumPy; Parquet; SciPy; Astropy; scikit-learn; XGBoost; LightGBM; MAPIE as a candidate for evaluation; SHAP; Git. The stated compute priority is CPU-first, with future accelerator support. Target operating systems are Windows, Linux and macOS. Target product forms are an installable application, dashboard and API.

**Scientific boundary stated in the worksheet:** code or architecture alone does not validate a capability. A final capability requires successful execution, tests and recorded technical and scientific evidence. Planned capabilities must not be described as already validated.

## Submitted 12-month plan

The final worksheet defines four phases, each three months:

| Phase | Duration | Cost (million IRR) | Stated output |
|---|---:|---:|---|
| Final architecture, cloud CPU infrastructure, data pipeline and data management | 3 months | 1,015 | Operational infrastructure, data pipeline, storage and data versioning |
| Analysis engine, feature extraction, ML training/evaluation and classification | 3 months | 1,205 | Analysis/classification engine, trained models and evaluation documents |
| Advanced AI, anomaly detection, uncertainty, explainability, Backend, API and dashboard integration | 3 months | 1,255 | Integrated analysis/discovery system, operational APIs and dashboard |
| Scientific/technical validation, security and stability tests, optimisation, documentation and packaging | 3 months | 1,525 | Market-presentable version, validation reports, technical documents and installer |
| **Total** | **12 months** | **5,000** | |

The worksheet separately says that Phase 0 and six months of prototype development have already taken place. It does not explicitly define in the extracted text whether the 12-month schedule begins immediately after Park acceptance. Do not infer a start date or silently merge this schedule with the earlier six-month statement.

## Submitted budget

Materials and infrastructure: **2,050 million IRR**.

- Cloud CPU processing: 960 million IRR.
- Cloud storage and backups: 480 million IRR.
- Dashboard/API hosting: 480 million IRR.
- Data transfer and network traffic: 50 million IRR.
- Domain, SSL and basic access security: 80 million IRR.

Services: **2,950 million IRR**.

- ML engineering and dashboard development: 2,100 million IRR.
- Astronomy and observational-data consultation: 300 million IRR.
- Software registration and legal/financial services: 150 million IRR.
- Scientific publication, conference participation and marketing: 400 million IRR.

**Total project cost: 5,000 million IRR.**

## Submitted market and commercial estimates

| Measure | Submitted value |
|---|---:|
| Annual SAM | 16,000 million IRR |
| Annual SOM | 6 subscriptions / 6,000 million IRR |
| Estimated market share | 37.5% |
| Cost per subscription | 625 million IRR |
| Sale price per subscription | 1,000 million IRR |
| Stated gross margin | 37.5% |
| Estimated annual revenue | 6,000 million IRR from 6 subscriptions |

The presentation also states estimated demand of 6–8 subscriptions and planned annual supply of 6 subscriptions.

Potential customers listed: university astronomy/astrophysics/physics departments; research institutes; observatories; space-technology and remote-sensing companies; AI/ML research groups with astronomy applications; international survey researchers; and centres seeking specialist astronomical-data services.

Competitors listed in the worksheet: ALeRCE, SCoPe, Lasair, Fink, ANTARES, SNAD, BTSbot and university/research tools. The worksheet states that no direct domestic commercial competitor with the same scope was identified. The presentation's three highlighted competitors are ALeRCE, Lasair and Fink.

### Commercial wording to preserve

The worksheet's revenue table uses **six subscriptions**. The presentation's revenue-model checkbox marks **product sales**, while its table also uses six subscriptions. The annual-subscription checkbox is not marked in the extracted slide text. Preserve this as a source-document ambiguity; do not silently decide whether the commercial offer is a perpetual product sale, annual subscription or both.

The submitted SAM/SOM and market-share values are estimates. They are not verified customer contracts, sales or achieved market share.

## Funding and Park support request

Funding sources in the worksheet:

| Source | Amount (million IRR) |
|---|---:|
| Park growth-centre financing | 3,000 |
| Founders' contribution | 500 |
| Investor, bank financing and other sources | 1,500 |
| **Total** | **5,000** |

Requested Park support:

- 3,000 million IRR in financing.
- 15 m² of workspace.
- Business, financing, tax, insurance and legal consulting.
- Commercialisation support, including marketing and sales of the product.
- Applicable legal benefits of Park establishment.

## Presentation structure

1. Product title and Tir 1405 date.
2. Company profile, including company start date and activity fields.
3. Key team members and roles.
4. Market problem and target customers.
5. Product idea, technology field and laboratory-prototype status.
6. Product-introduction visual area.
7. Embedded 85.67-second product-demo video.
8. Technology steps, innovation, IP status and technology-acquisition method.
9. Licences, certificates, patent or customer-contract evidence area.
10. Competitor comparison and selected differentiation.
11. SAM/SOM, market share, unit cost, sale price, margin and capacity.
12. Revenue estimate, revenue-model selection and project-cost summary.
13. Four-phase 12-month plan.
14. Requested Park support.

## Reconciliation rules for project documentation

- These two files are the final source of truth for the submitted Park application and presentation.
- Replace older draft values for market size, SOM, market share, unit cost, sale price, margin, revenue, budget, funding, schedule and requested Park support with the values in this record. Keep old dated records as history; do not erase them.
- Keep technical implementation status separate from the submitted product vision. This record does not prove that Preview 6 has been released or that every stated capability has passed scientific validation.
- Keep the frozen v0.2.0 scientific baseline, source provenance, model/data identity and fail-closed validation rules unchanged unless a separate evidence-based decision authorises a change.
- Record conflicts and ambiguities explicitly. In particular, do not infer the start date of the 12-month plan or resolve the product-sale/annual-subscription wording without the Project Owner's decision.
- GitHub remains authoritative for source code, commits, CI, releases and repository artifacts. This document records the final Park-submission content, not runtime evidence or Park acceptance.


## Independent document-structure and consistency review

The submitted ZIP and both inner-file SHA-256 values were independently recomputed from the uploaded archive and match the values above. The submitted files were not edited.

### Worksheet schedule

- The DOCX contains 159 body paragraphs and 13 tables.
- The 12-month schedule grid is not empty: blue-shaded cells mark Phase 1 in months 1–3, Phase 2 in months 3–6, Phase 3 in months 6–9, and Phase 4 in months 9–12.
- These are relative month spans only. No calendar start date is stated in the worksheet.
- Keep the six-month laboratory-prototype narrative separate from the submitted 12-month implementation plan. The worksheet text does not explicitly state the calendar start date of the 12-month plan; explain the intended post-acceptance start orally, without adding dates to the submitted form.

### Presentation consistency item

- The PPTX contains 14 slides and one embedded MP4 file.
- Slide 12 marks **product sales** as the selected revenue model and leaves **annual subscription** unselected.
- The worksheet's commercial tables describe six subscriptions, a sale price of 1,000 million IRR per subscription, and annual revenue of 6,000 million IRR.
- This is a presentation-level wording/selection ambiguity. Do not silently change the submitted deck. Be ready to explain whether each subscription is a product licence sold for an annual term or whether the intended revenue model is an annual subscription.
- A LibreOffice PDF conversion showed overlapping Persian headings on slide 12. This may be a font/RTL rendering difference and is not proof that Microsoft PowerPoint renders the slide incorrectly. Verify slide 12 in the actual presentation environment before relying on the LibreOffice rendering.

### Team-table fields

- Two named team entries are present; the third row is blank.
- In the extracted DOCX table, full-time/part-time and military-service selection cells are unmarked. Verify the rendered form and prepare concise answers if the Park asks. Do not infer the missing values.

### Commercial assumptions

The submitted market values remain estimates, not independently verified sales or customer commitments:
- Annual SAM: 16,000 million IRR.
- Annual SOM: six subscriptions / 6,000 million IRR.
- Implied SOM/SAM ratio: 37.5%.
- Unit cost: 625 million IRR; sale price: 1,000 million IRR; stated gross margin: 37.5%.

Keep the development budget of 5,000 million IRR separate from the annual revenue estimate. Do not present the difference between revenue and development budget as net profit.
