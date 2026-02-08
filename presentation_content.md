# Lumen Project Presentation Content

**Instructions:** Use the content below to create your 10-slide Google Slides presentation.

---

### Slide 1: Title Slide

**Title:** Lumen: Cognitive-Adaptive Content Recommendation Engine
**Subtitle:** Optimizing for Learning Outcomes & Mental Clarity
**Your Name:** P Nikhil Kumar
**Module:** AI Applications (Module E)

---

### Slide 2: Problem Overview

**The Challenge:**

* **Information Overload:** Modern feeds (YouTube, TikTok) flood users with infinite content tailored for *engagement* not *utility*.
* **The "Doom-Scroll" Loop:** Algorithms prioritize watch time and click-through rates, leading to cognitive fatigue and distraction.
* **Lost Focus:** Difficulty in finding "high-signal" educational content amidst "noise".

**The Opportunity:**

* Can an AI system model human cognition to protect attention?
* Shift from "Maximizing Time on App" → "Maximizing Learning Flow".

---

### Slide 3: System Design - Architecture

**Core Design:** Multi-Agent / Engine Architecture

* **Bio-Sensor Engine:** Ingests simulated User Telemetry (scroll speed, click patterns) to infer raw signals.
* **Digital Twin:** A state machine that models the user's real-time `CognitiveState` (Fatigue, Focus, Dopamine Levels).
* **Reality Tuner:** Heuristic ranking engine. Adjusts content weights based on the User's state (e.g., boosts simpler content when fatigued).
* **Chameleon UI:** Adaptive Frontend (Next.js) that changes themes (colors, layout) to match the cognitive mood.

*(Visual Suggestion: Use the Architecture Diagram from README.md)*

---

### Slide 4: System Data Flow

**How it Works (The Loop):**

1. **Input:** User interactions (scrolls, dwell time).
2. **Processing (Backend):**
    * Bio-Sensor detects "High Fatigue".
    * Digital Twin updates state to `REST_MODE`.
3. **Adaptation:**
    * Reality Tuner re-ranks feed: Deprioritizes complex "Expert" papers, Boosts "Calming/Inspiring" videos.
4. **Output (Frontend):**
    * Chameleon UI switches theme to Warm Amber (Low Blue Light).

---

### Slide 5: Key Innovation - The Digital Twin

**Modelling the User:**

* **State Machine:** Tracks 3 Core Metrics:
  * **Fatigue:** Rising value triggers `Rest Mode`.
  * **Focus:** High value triggers `Deep Work Mode`.
  * **Dopamine:** High variance triggers "Serendipity" (surprise) injections.
* **Semantic Search:** Uses `ChromaDB` + `SentenceTransformers` (`all-MiniLM-L6-v2`) to understand content *meaning*, not just keywords.
* **Deep Research:** Integrates `Linkup API` to fetch live academic papers when "Curiosity" is high.

---

### Slide 6: Demo Snapshot - Focus Mode

**Scenario:** User is energetic and searching for "Rust Programming".
**System Response:**

* **State:** `FOCUS` (Low Fatigue, High Focus).
* **UI Theme:** **Cyan/Crisp White**. High contrast for alertness.
* **Content Feed:**
  * Prioritizes `Difficulty: EXPERT` and `Category: Programming`.
  * Shows dense, high-signal tutorials and documentation.

*(Visual Note: Include a screenshot of the app with Cyan theme showing technical content)*

---

### Slide 7: Demo Snapshot - Rest Mode

**Scenario:** User has been scrolling rapidly (Doom-scrolling behavior detected).
**System Response:**

* **State:** `REST` (High Fatigue).
* **UI Theme:** **Warm Amber/Dark**. Softer, reduced blue light to lower strain.
* **Content Feed:**
  * Prioritizes `Mood: CALMING` or `INSPIRING`.
  * Filters out high-cognitive-load academic papers.
  * Shows: "Sleep Toolkit", "Meditation Guides", simple explanatory videos.

*(Visual Note: Include a screenshot of the app with Amber theme showing relaxing content)*

---

### Slide 8: Technical Results & Performance

**Quantitative Metrics:**

* **Latency:** Keyword + Semantic Search & Re-ranking < **200ms**.
* **Vector Search:** `ChromaDB` query time < **50ms** for 1000 items.
* **Efficiency:** Lightweight embedding model running locally on CPU.

**Qualitative Results:**

* **Simulation Success:** Validated transitions from "Doom-scroll" to "Flow" using mock telemetry.
* **Dynamic Adaptation:** Feed successfully changes top recommendations entirely based on simulated fatigue levels (proven in `lumen_walkthrough.ipynb`).

---

### Slide 9: Key Learnings & Ethical AI

**What I Learned:**

* **Beyond Engagement:** Optimizing for "Well-being" requires fundamentally different objective functions than standard RecSys.
* **Hybrid Search:** Combining Vector Search (Semantic) with Heuristic Filtering (Cognitive State) offers the best balance of relevance and personalization.

**Ethical Considerations:**

* **Privacy-First:** All cognitive modeling happens **locally**. No biometric data is sent to the cloud.
* **Breaking Bubbles:** The "Serendipity" variable forces the system to show diverse viewpoints to prevent echo chambers.

---

### Slide 10: Conclusion & Future Scope

**Summary:**

* Lumen demonstrates a "Humane" alternative to attention-economy algorithms.
* Successfully implemented full stack: Data Pipeline -> Vector DB -> Inference Engine -> Adaptive UI.

**Future Evaluation & Roadmap:**

* **LLM Evaluation:** Usage of LLMs to summarize clickbait titles into honest descriptions.
* **Eye-Tracking:** Integrating privacy-preserving webcam gaze detection for real attention metrics.
* **Linkup Agent:** Autonomous multi-step research for complex user queries.
