# PRD: Lumen Phase 2 — Advanced Cognitive Integration

## 1. Overview

This document outlines the technical requirements for implementing the "Phase 2" features of Lumen, transitioning from the current functional MVP to a fully cognitive-adaptive system.

---

## 2. Feature Specifications

### 2.1 Narrative Mode (DAG-based Learning)

* **Objective**: Replace the linear step-based system with a Directed Acyclic Graph (DAG) for non-linear learning paths.
* **Requirements**:
  * **Backend**: Implement a `DAG` data structure to handle node dependencies (e.g., node B requires node A).
  * **API**: Endpoints to fetch "Unblocked Nodes" based on user progress.
  * **Frontend**: A visual "Arc Explorer" (using something like React Flow) to show the user their learning journey.

### 2.2 Advanced Bio-Sensor Engine (High-Fidelity)

* **Objective**: Move beyond basic scroll speed to multi-signal heuristics.
* **Requirements**:
  * **Signals**: Integrate "Click Latency," "Dwell Time Variation," and "Scroll Acceleration Patterns."
  * **State Mapping**: Fuzzy logic or a simple ML classifier to map signals to `Focused`, `Scattered`, `Fatigued`, or `Deep Flow` states.
  * **Context**: Include "Time of Day" as a weighting factor for fatigue calculation.

### 2.3 Chameleon UI (Generative & Dynamic)

* **Objective**: Implement "vibrancy" and "emotional resonance" through UI.
* **Requirements**:
  * **Generative CSS**: Create a system that generates complex gradients and tailors spacing/typography based on mood.
  * **Transition System**: Smooth, non-disruptive morphing between themes using Framer Motion.
  * **Content Sensitivity**: Extract color palettes from thumbnails or analyze transcript sentiment to adjust the global accent color.

### 2.4 Persistent Digital Twin & User Auth

* **Objective**: Transition from in-memory stubs to a production-ready persistence layer.
* **Requirements**:
  * **Database**: Integrate PostgreSQL (for structured profile data) and ChromaDB persistence for search history.
  * **Auth**: OAuth2 or simple JWT-based auth for secure user sessions.
  * **State Persistence**: Knowledge levels and dopamine load must persist across sessions.

### 2.5 Reality Tuner Controls

* **Objective**: Give users manual control over the "Tuning" algorithm.
* **Requirements**:
  * **Sliders**: Frontend controls for `Serendipity` (discovery vs. familiarity) and `Complexity` (easy vs. advanced).
  * **Real-time Re-ranking**: Search results should re-sort instantly when sliders are moved.

---

## 3. Technical Roadmap

### Milestone 1: Persistence & Auth

* PostgreSQL setup.
* User Profile migration.
* Knowledge state persistence.

### Milestone 2: Advanced Sensors & UI

* High-fidelity telemetry collection.
* Generative CSS theme engine.
* Smooth mode transitions.

### Milestone 3: Narrative DAGs & Tuner Sliders

* DAG engine implementation.
* Arc visualization UI.
* Reality tuner logic refinement.

---

## 4. Success Criteria

* **User Retention**: Persistence allows for long-term "Knowledge Growth" tracking.
* **User Satisfaction**: Cognitive mood adapts precisely to telemetry signals.
* **Platform Utility**: Narrative Mode provides clear value over standard YouTube playlists.
