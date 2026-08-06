# UCLA COSMOS Cluster 6 — "From Medicine to Hollywood: Artificial Intelligence for Speech and Imagery"
### A Detailed Report on Topics, Knowledge, and Skills Covered

*Compiled from public UCLA primary sources and documentation of past sessions (2024–2026). Last updated: June 2026.*

---

## How to read this report

Each claim is graded for evidentiary strength:

- **[Confirmed]** — stated directly on an official UCLA primary source (the COSMOS Cluster 6 page, the COSMOS program pages, or a UCLA EE/Samueli article).
- **[Documented]** — attested by a specific real artifact (a named 2024 student project, Kadambi's CV, the program timetable).
- **[Well-grounded inference]** — *not* printed on the syllabus, but reliably reconstructed from the two instructors' own published research, courses, and lab work, which the cluster explicitly draws on. These describe the *likely* technical substance of the labs and are flagged as such.

This discipline matters: the official Cluster 6 page is rich on **structure** but thin on the **specific algorithms and libraries** used day to day. Where the report names concrete techniques (MFCCs, glottal-source estimation, NeRF, etc.), it is mapping the instructors' documented expertise onto the course — a strong but inferential bridge, marked accordingly.

---

## 1. At a glance

| Attribute | Detail |
|---|---|
| **Title** | Cluster 6: *From Medicine to Hollywood: Artificial Intelligence for Speech and Imagery* **[Confirmed]** |
| **Host** | UCLA COSMOS (California State Summer School for Mathematics and Science) |
| **Format** | 4-week **residential** pre-college summer program; on-campus living is **mandatory** **[Confirmed]** |
| **2026 dates** | July 5 – August 1, 2026 **[Confirmed]** |
| **Audience** | High-school students; California residents. *(2026 grade-eligibility — reported as roughly rising 8th through rising 11th graders — is time-sensitive and was only medium-confidence in sourcing; **confirm on the official apply page**.)* **[Partly verified]** |
| **Cluster size** | ~20–28 students **[Confirmed]** |
| **Instructors** | Prof. **Abeer Alwan** (speech) + Prof. **Achuta Kadambi** (imagery) **[Confirmed]** |
| **Core arc** | Python onramp → **2 weeks speech** (1-D signals) → **2 weeks image processing** (2-D signals) → group capstone **[Confirmed]** |
| **Prerequisite** | Calculus AB **required**; AP Computer Science recommended; Python experience preferred **[Confirmed]** |
| **Capstone** | 3–4 student group research project; PowerPoint + poster presented to parents on closing day **[Confirmed]** |
| **Tuition (2026)** | $5,518 + $46 application fee **[Confirmed]** |
| **Years offered** | 2024 (inaugural), 2025, 2026 **[Documented]**; no evidence of 2023 |

**One-paragraph summary.** Cluster 6 teaches high-schoolers how artificial intelligence processes the two signals humans use most — **sound (1-dimensional)** and **images (2-dimensional)** — and deliberately frames them as two views of the *same* signal-processing toolkit. The first two weeks (Prof. Alwan) cover **speech processing**; the last two (Prof. Kadambi) cover **image processing / computer vision**. Both halves are anchored in two real-world domains that give the cluster its name: **medicine** (via UCLA Hospital connections) and **entertainment / Hollywood**. Students learn Python from scratch, work hands-on with real data in afternoon computer labs, and finish with a team research project — some of which the program says have been accepted at international conferences.

---

## 2. Program context: what COSMOS is

COSMOS is a rigorous, four-week **residential** STEM summer program run on several University of California campuses. Admitted students are **pre-selected into a single cluster** for the whole program and are **required to live on campus** for the duration; there is no commuter option, and completing the residential program (including the final poster session) is tied to the certificate of completion. **[Confirmed]**

Beyond the technical cluster, every COSMOS student also takes a **writing / science-communication course** that runs in parallel. In it, students draft a **technical/scientific abstract** and build their **project and poster**, culminating in a **mandatory poster presentation on the final Friday** that is required for program certification. This is why Cluster 6's capstone deliverables are a *PowerPoint + a poster* rather than, say, a code submission. **[Confirmed]**

**2026 logistics.** Program runs **July 5 – August 1, 2026**; tuition **$5,518** plus a **$46** application fee. UCLA offers **10 clusters** in 2026 (Cluster 6 is on the roster; an unrelated cluster, Cluster 3, is marked "not offered in 2026"). **[Confirmed]**

> **Disambiguation note.** Two UCLA lab pages that surface in searches — `wireless.ee.ucla.edu/cosmos` and `loris.seas.ucla.edu/cosmos-2025` — belong to **Cluster 8** ("Bit by Bit: Mathematics and Technologies of the Information Age," Profs. Dolecek & Roberts), **not** Cluster 6. Their content (information theory, software-defined radios, error-correcting codes) should **not** be attributed to Cluster 6.

---

## 3. The instructors — and why the cluster is split the way it is

The two halves of the cluster map one-to-one onto the two instructors' research programs. This is the single most reliable lens for reconstructing the technical content. **[Confirmed]**

### Prof. Abeer Alwan — the "Speech" half (Weeks 1–2)

- **Distinguished Professor**, Department of Electrical & Computer Engineering, UCLA. **[Confirmed]**
- Director of the **Speech Processing and Auditory Perception Laboratory (SPAPL)** (founded 1992). IEEE / Acoustical Society of America / ISCA Fellow. **[Confirmed]**
- **Stated research interests:** *digital speech processing, noise-robust speech recognition, models of speech production and perception.* **[Confirmed]**
- **Documented technical depth** (from SPAPL publications): audio signal processing; **MFCC**-based feature analysis; **speech enhancement** ("Log-Spectral Enhancement for Robust Speech Recognition," plus a speech-enhancement patent); **F0 / pitch estimation** ("SAFE: A Statistical Approach to F0 Estimation"; the lab's current **FusedF0** DNN project); **glottal-source processing**; **acoustic-to-articulatory inversion** (Maeda articulatory model); **speaker identification** (NSF-funded); **subglottal-resonance / speaker-height & age estimation**; **HMM-based spectrographic reconstruction** for noise-robust ASR; children's-speech ASR; voice-based **depression** detection. **[Documented]**

### Prof. Achuta Kadambi — the "Imagery" half (Weeks 3–4)

- **Associate Professor**, Departments of Electrical & Computer Engineering *and* Computer Science, UCLA. **[Confirmed]**
- Director of the **Visual Machines Group**; co-author of the MIT Press textbook *Computational Imaging* (2022). **[Confirmed]**
- **A former COSMOS participant himself** (attended as a high-schooler in the mid-2000s) — used by the program as a "came back to teach it" hook. **[Confirmed]**
- **Stated research interests:** *AI, Spatial AI / Spatial Intelligence, Physics-based Vision, Computational Imaging*; foundation models applied to 3D vision. **[Confirmed]**
- **Teaches at UCLA:** EE 102 (Digital Signal Processing), CS 188 (Computer Vision), EE 239 (Computational Imaging), EE 211 (Digital Image Processing) — i.e., the exact ladder of courses the imagery weeks compress for high-schoolers. **[Confirmed]**
- **Signature applied theme:** **racial/skin-tone bias in medical devices** (pulse oximeters, camera-based heart-rate sensors), which he argues is rooted in *device physics* (light–melanin interaction), not merely unrepresentative data. This directly bridges the "From Medicine" theme with an AI-fairness lesson. **[Documented]**

---

## 4. Curriculum architecture — the four-week arc

```
Days 1–~3   PYTHON ONRAMP (programming bootcamp, browser-based)
Weeks 1–2   SPEECH PROCESSING        — Prof. Alwan   — speech as a 1-D signal
Weeks 3–4   IMAGE PROCESSING / VISION — Prof. Kadambi — images as a 2-D signal
Throughout  Afternoon hands-on COMPUTER LABS on real medical + entertainment data
            + parallel WRITING/COMMUNICATION course (abstract, poster)
Final Friday GROUP CAPSTONE: PowerPoint + poster, presented to parents
```

**The unifying pedagogical idea.** The instructors explicitly teach "the common **synergies between processing speech (a 1-dimensional signal) and images (a 2-dimensional signal)**." The motivating narrative is consumer-facing AI: *"how does Siri understand speech?"* and *"how does a self-driving car recognize objects?"* Students build algorithms to **analyze, synthesize, and recognize** soundwaves and images. **[Confirmed]**

**Daily rhythm:** **morning lectures + afternoon hands-on computer labs**, every day. **[Confirmed]**

### Programming onramp (first days) **[Confirmed]**
Python is taught **from the basics** — the page enumerates: *assignments, variables, operations, functions, parameters, return statements, loops and conditionals, and modules.* Students are **not** assumed to arrive fluent (despite Python being "preferred"); the bar coming in is being able to average a list, sort a list, and concatenate strings.

---

## 5. Part A — Speech Processing (Weeks 1–2)

### 5.1 What is explicitly confirmed
From the 2024 cohort's own account, Prof. Alwan's lectures cover **the mechanics of speech production** and **audio signal analysis**. **[Confirmed]** Labs use **real data**, explicitly including **medical-domain** data (not toy data). **[Confirmed]**

### 5.2 The likely technical content (reconstructed from SPAPL) **[Well-grounded inference]**
These are the beginner-accessible topics that Alwan's research and outreach map directly onto, and they form the most probable substance of the speech labs:

- **The spectrogram** as the entry point — a time–frequency display where darkness encodes energy (Alwan's own beginner framing).
- **Speech production physiology → acoustics:** the source–filter model; how the **vocal tract** shapes sound; **formants**; why **vocal-tract length is inversely related to formant frequency** (taller speakers → lower formants).
- **Pitch / fundamental frequency (F0):** estimating pitch from a waveform (the lab's FusedF0 / SAFE research lineage).
- **Feature extraction:** **MFCCs** (Mel-Frequency Cepstral Coefficients) — the workhorse feature of classical speech AI.
- **Speaker characterization / biometrics:** estimating **speaker height and age** from speech using **subglottal resonances, formants, MFCCs, and Gaussian Mixture Models** — a clean *medical/biometric* application matching "From Medicine."
- **Speech in noise & enhancement:** why automatic speech recognition degrades in noise (even where humans hear perfectly), motivating **noise-robust ASR** and **speech enhancement**.
- **Developmental / children's speech:** acoustic correlates (pitch, formants, duration) shrink and stabilize toward adult ranges by ~13–14 years — a concrete, teachable empirical pattern.
- **Medical speech diagnostics:** voice-based detection of conditions such as **Major Depressive Disorder** — speech as a clinical biosignal.

### 5.3 Speech skills a student leaves with
Reading and interpreting **waveforms and spectrograms**; extracting acoustic features in Python; reasoning about **how anatomy maps to acoustics**; building a simple classifier/estimator from speech features; understanding why machine speech recognition is *hard* (variability, train/test mismatch, limited data).

---

## 6. Part B — Image Processing & Computer Vision (Weeks 3–4)

### 6.1 What is explicitly confirmed
Prof. Kadambi teaches the **Fourier Transform** and **convolution** as the core computational techniques, with emphasis on their **applications in computer vision**. **[Confirmed — named verbatim by the 2024 cohort.]** Labs again use **real data** from medicine and entertainment. **[Confirmed]**

### 6.2 The likely technical content (reconstructed from the Visual Machines Group) **[Well-grounded inference]**
- **Images as 2-D signals:** extending the 1-D speech ideas — the **2-D Fourier Transform**, **convolution / filtering**, edge detection, blurring/sharpening.
- **Computer-vision fundamentals:** object/feature recognition (the "how self-driving cars see" thread).
- **Computational imaging** (Kadambi's textbook domain): the imaging pipeline (optics, sensors, illumination), light as the **plenoptic function / light rays**, and model-based vs. data-driven vs. hybrid image reconstruction.
- **Depth & 3-D vision:** **LiDAR / time-of-flight**, depth imaging, and modern 3-D scene representation (**NeRF / neural radiance fields**, Gaussian splatting) — the "Spatial AI" frontier.
- **Remote photoplethysmography (rPPG):** recovering **heart rate from facial video** by measuring tiny color changes from blood flow — *the documented 2024 student-project topic* (see §11).
- **Medical-imaging fairness:** how **melanin interferes with the optical PPG signal**, biasing pulse oximeters and camera heart-rate sensors against darker skin — a bias **rooted in physics**, and Kadambi's group's **camera + 77 GHz radar fusion** fix (SIGGRAPH 2022). A flagship "Medicine + fairness" case study.

### 6.3 Image/vision skills a student leaves with
Treating an image as a numeric array/signal; applying **convolution and the Fourier transform** to images in Python; basic **computer-vision** pipelines; understanding **computational-imaging** and **3-D/depth** concepts conceptually; and critically evaluating **AI fairness / dataset-and-physics bias** in real medical devices.

---

## 7. Cross-cutting themes (the "glue" of the cluster)

1. **The 1-D ↔ 2-D signal synergy.** The entire pedagogy is built on showing that speech and images are the *same kind of object* under different dimensionality — so Fourier analysis, convolution/filtering, and feature extraction transfer from sound to pixels. **[Confirmed]**
2. **Medicine ↔ Hollywood.** Every concept is anchored in one of two domains: **medical** applications (UCLA Hospital, biosignals, diagnostics, device fairness) and **entertainment** applications (AI for visual creation, Hollywood studio work). **[Confirmed]**
3. **AI fairness & ethics in medicine.** The pulse-oximeter / rPPG skin-tone-bias thread gives students a concrete, physics-grounded lesson that "AI bias" isn't only about data — sometimes it's baked into the sensor. **[Documented]**
4. **From consumer AI to research.** Framing starts at "Siri" and "self-driving cars" and ends at a genuine team research project. **[Confirmed]**

---

## 8. Tools, libraries & software environment

**What is confirmed:**
- **Python** is the **sole named programming language**, taught from scratch via the onramp. **[Confirmed]**
- The only **recommended equipment is "a laptop with web-browsing capabilities,"** with loaner options — strongly implying the labs run in a **browser-based / hosted notebook environment** (e.g., a Colab-style setup) rather than locally installed toolchains. *(The Colab inference itself is low-confidence — the page never names it.)* **[Confirmed laptop requirement; environment inferred]**

**What is *not* documented (an important honest gap):**
- **No public primary source names any specific library** — *not* `librosa`, `scipy`, `OpenCV`, `scikit-image`, `PIL`, `PyTorch`, `TensorFlow`, `Keras`, `MATLAB`, or `Praat`/`Parselmouth` in connection with this cluster. The absence is itself a finding; any specific stack would be a field-norm guess, not a fact.
- The one **named model** anywhere in the record is **EfficientPhys**, which a 2024 student studied. Its reference implementation is a **PyTorch** model in the third-party `ubicomplab/rPPG-Toolbox` — but there is no evidence students ran that toolbox versus studying the model conceptually. **[Documented model name; tooling unconfirmed]**
- Kadambi's own ***Computational Imaging* textbook** (free PDF at `imagingtext.github.io`, with end-of-chapter exercises) is a natural reference for the imagery half, but there is **no evidence it is formally assigned**. **[Instructor's text; not confirmed courseware]**

---

## 9. Hands-on labs & datasets

- Work happens in a dedicated **"Computer Lab"** using **real data from two application domains: (a) medicine and (b) entertainment**, tied to UCLA Hospital and Hollywood respectively. **[Confirmed]**
- **Guest speakers** — *"industry and faculty practitioners"* — introduce cutting-edge topics at a high-school-appropriate level. **[Confirmed]**
- **Specific dataset names are not published.** From Alwan's lab, plausible real-data sources include children's/developmental-speech corpora (one collected with the **Jibo** social robot); from Kadambi's lab, video-based physiological datasets (e.g., his group's diverse-skin-tone **VITAL** dataset). These are **research-backdrop** examples, not confirmed cluster datasets. **[Well-grounded inference]**

---

## 10. The capstone group research project

- **Teams of 3–4 students** do a **group research project** inspired by the class material. **[Confirmed]**
- **Deliverables:** a **PowerPoint presentation** *and* a **poster**, shared with **parents on closing day**; the poster session is the program-wide completion requirement. **[Confirmed]**
- **Conference claim — handle with care:** the official page states *"in the past, some of the projects have been accepted for presentations at International conferences."* This is **program self-report**: **no specific project title, venue, or year is publicly documented anywhere** (not on the cluster page, not in either professor's publication list, not via external search). Topically adjacent published papers from Kadambi's group (rPPG/plethysmography) are **graduate-student** work with **no COSMOS attribution**. Treat the conference claim as plausible but **unverified**. **[Confirmed wording / unverifiable substance]**

---

## 11. A documented real student project (2024)

The single concrete, sourced example of what students actually build:

> **Ellie Zhou (COSMOS 2024)** conducted *"a comparative study on different models used to estimate heart rate from facial video"* — i.e., **remote photoplethysmography (rPPG)**. Her project centered on the **EfficientPhys** model, which she described as *"designed to be computationally efficient… it bypasses traditional preprocessing steps and works directly with raw video frames."* She credits both **Prof. Kadambi** (Fourier transform, convolution, computer vision) and **Prof. Alwan** (speech production, audio signal analysis) as her instructors. **[Documented — UCLA EE "COSMOS Spotlight," published Feb 12, 2025.]**

This is an **imagery-half (Kadambi) project** that sits squarely on his own research line (camera-based vitals + medical-device fairness), illustrating how the cluster funnels students from lectures into a real, publishable-adjacent research question.

*(Attribution note: the Spotlight article does not print the literal string "Cluster 6," but the two named instructors co-teach **only** this cluster, and the described content matches it exactly — so the attribution is solid.)*

---

## 12. Field trips & external exposure **[Confirmed; all listed as "Possible"]**

From the cluster description and field-trip section:

- **UCLA Hospital** — meet participating **physicians** (medical thread).
- **A Hollywood entertainment studio** that uses **AI for visual creation** (entertainment thread).
- **Possible off-campus trips:** an **AI startup** in the LA entertainment area, and the **NASA Jet Propulsion Laboratory (JPL)**.
- **Possible on-campus visits:** **UCLA Medical School (Head & Neck)**, the **Linguistics Department**, and the Computer Science **"Internet Museum"** (Boelter Hall — site of the first ARPANET node).

*(All trips are prefixed "Possible" on the official page — they are tentative, not guaranteed.)*

---

## 13. Daily & weekly schedule

**Cluster-specific:** morning lectures, afternoon hands-on computer labs. **[Confirmed]**

**Program-wide timetable (applies to all clusters, Mon–Fri):** **[Confirmed]**
| Time | Activity |
|---|---|
| 7:00 AM | Breakfast |
| 8:00 AM | Morning announcements |
| 9:00 AM – 12:00 PM | Morning class & lab |
| 12:00 PM | Lunch |
| 1:00 – 5:00 PM | Afternoon class & lab |
| 5:00 – 7:00 PM | Dinner |
| 7:00 – 10:00 PM | Nightly activities, study & free time |
| 10:30 PM | Quiet hours |

≈ **6 hours of class/lab per day.** Weekends: organized Saturday activities; Sunday study/free time. Attendance at activities and field trips is mandatory. **[Confirmed]**

> **No public day-by-day or week-by-week Cluster 6 syllabus exists.** The week-1-2-speech / week-3-4-imagery split plus the opening Python onramp is the finest-grained published breakdown.

---

## 14. Skills matrix — what a graduate of Cluster 6 can do

| Domain | Concrete skills |
|---|---|
| **Programming** | Write Python from fundamentals (variables, functions, loops, conditionals, modules); work in a notebook environment |
| **Math foundations** | Fourier transform, convolution, basic signal processing (shared across speech & images) |
| **Speech / audio** | Read waveforms & spectrograms; extract features (e.g., MFCCs, F0); reason about speech production → acoustics; build a simple speech classifier/estimator |
| **Images / vision** | Treat images as 2-D signals; apply convolution/filtering & 2-D Fourier analysis; basic computer-vision pipelines; grasp computational-imaging & 3-D/depth concepts |
| **Applied AI** | Use/compare real models (e.g., rPPG heart-rate estimation) on real medical & entertainment data |
| **AI ethics** | Analyze fairness/bias in medical AI devices, including physics-rooted (not just data-rooted) bias |
| **Research & communication** | Frame a research question, work in a 3–4 person team, write a scientific abstract, build & present a poster + slides |

---

## 15. Offering history & verifying the current run

- **2024** — inaugural year (UCLA's first COSMOS cohort); documented via the Ellie Zhou Spotlight. **[Documented]**
- **2025** — confirmed (Kadambi's CV lists COSMOS co-instructor years "2025, 2024"; archived cluster page). **[Documented]**
- **2026** — on the live roster; dates July 5 – Aug 1, 2026. **[Confirmed]**
- **2023** — no positive evidence; Kadambi's CV omits it. Likely the cluster did not run before 2024. **[Inference]**

> Because COSMOS cluster offerings change year to year, always reconfirm against the current **cosmos.ucla.edu/cluster-courses** index before relying on a future offering.

---

## 16. Honest caveats & what could *not* be pinned down

1. **No published week-by-week syllabus** — the internal lecture/lab sequence is reconstructed, not documented.
2. **No named software libraries** for the labs (only "Python" is confirmed).
3. **No verifiable conference paper** behind the "accepted at international conferences" claim.
4. **No named TAs / teaching staff** for Cluster 6 (the program-wide model is faculty + a high-school Teacher Fellow + a graduate TA + an undergraduate Teaching Intern; none are named for this cluster). A scraped "Katherine Xia" contact is **unverified**.
5. **Specific datasets** used in the Computer Lab are not published.
6. Many **named techniques** (MFCC, glottal-source, NeRF, LiDAR, etc.) are **inferred from instructor research**, not confirmed syllabus items — high-probability, but explicitly inferential.

---

## 17. Key sources

**Primary (UCLA):**
- Official Cluster 6 page: `cosmos.ucla.edu/cluster-courses/cluster-6-from-medicine-to-hollywood-artificial-intelligence-for-speech-and-imagery/`
- COSMOS program pages: `cosmos.ucla.edu/cluster-courses/`, `/overview/`, `/faqs/`, `/home/apply/`
- UCLA EE "COSMOS Spotlight" (2024 student Ellie Zhou): `ee.ucla.edu/ucla-cosmos-spotlight/`
- Abeer Alwan: `samueli.ucla.edu/people/abeer-alwan/`; SPAPL lab `seas.ucla.edu/spapl/`; "Figures of Speech" interview
- Achuta Kadambi: `samueli.ucla.edu/people/achuta-kadambi/`; Visual Machines Group `visual.ee.ucla.edu/`; CV (lists COSMOS years); *Computational Imaging* `imagingtext.github.io`
- Kadambi medical-device-bias coverage (UCLA Samueli / Science column)

**Lower-reliability (echo the official text; used only for corroboration):** SummerBoss, CollegeEssayGuy, GradAchiever, Inspirit AI.

---

*Methodology: two adversarial deep-research passes (web fan-out → source fetch → multi-vote claim verification → synthesis). In pass 1, 25 core claims were verified 3–0 (0 refuted). Pass 2 closed gaps on schedule, field trips, tools, projects, and offering years — and in doing so **corrected two overreaching claims** (that EfficientPhys was the "only" named tool, ignoring Python; and that "only JPL" was tentative, when all listed field trips are tentative) and corrected the misattribution of two UCLA lab URLs that actually belong to Cluster 8.*
