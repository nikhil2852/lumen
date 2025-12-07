# Product Requirements Document (PRD)

## Project Name: Lumen  
## Tagline: *Illuminate Intelligently.*  
## Version: 1.0  
## Status: In Development  
## Date: December 8, 2024  

---

# 1. Executive Summary

Lumen is a cognitive-adaptive content recommendation engine designed to bring clarity, structure, and purpose to digital consumption.

Traditional recommendation systems maximize engagement and retention, causing:

- Cognitive overload  
- Filter bubbles  
- Goal misalignment  

Lumen solves this by using a **Digital Twin architecture** that models the user’s:

- Real-time mental state  
- Emotional context  
- Long-term learning goals  

Along with a dynamic **Chameleon Interface** that adapts the UI based on content mood and mental state, Lumen transforms passive scrolling into an intentional, insightful journey.

---

# 2. Problem Statement

### Cognitive Overload  
Platforms bombard users with information regardless of their cognitive capacity.

### Filter Bubbles  
Algorithms reinforce biases, limiting diverse discovery.

### Goal Misalignment  
Platforms push dopamine-driven content over long-term value.

Lumen aims to create a healthier, intelligent ecosystem for content discovery.

---

# 3. Solution Overview

Lumen functions as an adaptive Content Operating System, combining four intelligent engines:

### 1. Bio-Sensor Engine  
Extracts behavioral signals (scroll speed, click latency) to infer cognitive state.

### 2. Digital Twin Core  
Maintains a real-time cognitive model (fatigue, focus, knowledge growth, dopamine load).

### 3. Reality Tuner  
Ranks content using relevance, serendipity, cognitive load, and user goals.

### 4. Chameleon Interface  
Adapts UI themes dynamically based on content metadata and user state.

---

# 4. System Architecture

Lumen uses a 4-layer microservice-style architecture:

---

## 4.1 Bio-Sensor Engine (Input Layer)

Heuristically interprets user behavior.

### Inputs:
- Scroll velocity  
- Click delay  
- Session duration  
- Time-of-day context  

### Output Vector:
[ Fatigue_Level (0–1), Focus_Level (0–1) ]

---

## 4.2 Digital Twin Core (State Layer)

A cognitive state machine that models:

- Fatigue  
- Knowledge growth  
- Dopamine saturation  
- Attention stability  

State updates occur after all user interactions.

---

## 4.3 Reality Tuner (Decision Layer)

A multi-factor ranking engine combining:

- Relevance  
- Serendipity  
- Cognitive load  
- User goals  
- Content complexity  

### Dynamic Behaviors:
- High fatigue → suppress complex content  
- High learning mode → promote educational arcs  
- High serendipity → introduce new content domains  

---

## 4.4 Chameleon Interface (Presentation Layer)

Dynamically modifies UI styling using generative CSS logic.

### Modes:

#### Focus Mode  
Minimal, high-contrast theme for learning.

#### Immersion Mode  
Cinematic dark theme for video or emotional content.

#### Rest Mode  
Soft, slow-paced theme when fatigue rises.

---

# 5. Detailed Feature Specifications

---

## 5.1 Digital Twin Dashboard

A sidebar displaying:

- Fatigue  
- Focus  
- Knowledge growth  
- Dopamine level  

Acts as a real-time cognitive mirror.

---

## 5.2 Cognitive Load Adaptation

### Triggers:
- Rapid scrolling  
- Erratic taps  
- Long sessions  

### System Response:
- Lock overstimulating content  
- Activate Rest Mode  
- Recommend calm, slower content  

---

## 5.3 Reality Tuner Controls

### Serendipity Slider  
Adjusts discovery ratio (0–100%).

### Complexity Slider  
Controls intellectual difficulty.

Helps users escape filter bubbles intentionally.

---

## 5.4 Goal-Based Narrative Mode

Transforms content into structured learning arcs using a **Directed Acyclic Graph (DAG)**.

### Example Arc:
Python Basics → Data Structures → ML Foundations → Neural Networks

---

## 5.5 Chameleon AI UI

Automatically applies CSS styles based on:

- Content emotion  
- Cognitive state  
- User mode  

Creates an immersive, emotion-sensitive experience.

---

# 6. Technical Stack

### Frontend:
- Streamlit

### Backend:
- Python 3.13  
- Custom cognitive models  

### Data Layer:
- Pydantic models  
- JSON metadata  

### AI Layer:
- Sentence-Transformers  

### External Integrations:
- Google API Client (schedule-aware context)

---

# 7. Implementation Roadmap (3 Weeks)

---

## Week 1 — Data & State Architecture
- Define Pydantic models  
- Build content metadata database  
- Implement Digital Twin logic  

---

## Week 2 — Engines & Recommendation Logic
- Implement Bio-Sensor Engine  
- Build Reality Tuner ranking logic  
- Add sliders for serendipity & complexity  

---

## Week 3 — UI & Integration
- Build Chameleon Interface  
- Implement Narrative Mode  
- Combine all modules  
- Final testing + documentation  

---

# 8. Success Metrics (KPIs)

### Cognitive Alignment  
Does content match stated goals?

### Fatigue Mitigation  
Reduction in rapid scrolling after adaptation.

### Discovery Diversity  
Percentage of new categories consumed.
