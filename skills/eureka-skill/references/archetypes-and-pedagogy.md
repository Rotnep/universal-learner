# Archetypes & Mechanism-First Pedagogy

Use this guide to structure the teaching flow and select the right interactive archetype for the learner's subject.

## The Mechanism-First Mastery Loop

Unlike quiz-first templates that test learners cold, Eureka labs build an accurate mental model first and then stress-test it through interaction and active recall.

| Stage | Goal | Required UI Pattern |
| :--- | :--- | :--- |
| **1. Causal Breakdown** | Explain why and how the system works step by step | Numbered causal chain (`Cause -> Mechanism -> Effect`), collapsible depth tabs ("Deep Mechanism", "Clinical Rationale"), and Normal-vs-Perturbed comparison cards |
| **2. Mechanism Sandbox** | Let the learner feel cause and effect directly | 2 to 4 live parameter sliders/toggles + SVG/Canvas live visual + Preset buttons (Baseline, Pathology/Edge Case, "Break the System") |
| **3. Predict & Diagnose** | Expose and fix common mental-model traps | 2 to 3 targeted Prediction or Misconception-Trap checks with instant Emerald/Rose feedback explaining *why* every option works or fails |
| **4. Apply & Retain** | Transfer knowledge to a realistic scenario | Short applied mini-case, 3-level Confidence Rating (`Low / Medium / High`), and `localStorage` review flag |

### Designing High-Signal Micro-Checks

- **Balance Option Lengths:** Keep all multiple-choice options similar in length and grammatical structure so learners cannot guess the answer by picking the longest option.
- **Explain Correct Answers Too:** Even when the learner answers correctly, display a concise one-sentence causal confirmation to reinforce the right mental model and catch lucky guesses.
- **Misconception-First Distractors:** Write every wrong option to represent a real, common mistake in the domain, and tailor feedback to correct that exact misconception.

## Four Domain Archetypes

Select one primary archetype based on the subject matter.

### 1. Physiology & Clinical Simulator

Best for Physical Therapy, Medicine, Neuroanatomy, Cardiopulmonary, Pathophysiology, and Pharmacology.

- **Core Visual:** Live SVG pathway or HiDPI Canvas waveform (such as Action Potential phases, Frank-Starling curve, V/Q mismatch, or spinal reflex arcs).
- **Signature Controls:**
  - **Normal vs. Pathology Toggle:** Instantly compare baseline physiology against a disease state (for example, demyelination, COPD air trapping, or UMN vs. LMN lesion).
  - **Intervention Simulator:** Apply a clinical treatment or test (such as PEEP, pursed-lip breathing, joint mobilization, or ion-channel blocker) and show the rationale alongside live physiological metrics.
- **Safety Note:** Clearly label educational simulations as simplified physiological models for study, not clinical diagnostic tools.

### 2. Biomechanics & 3D Workbench

Best for Kinesiology, Orthopedic PT, Robotics, Physics, and Spatial Anatomy.

- **Core Visual:** Interactive 2D Free Body Diagram (SVG/Canvas) with dynamic force/torque arrows, or an interactive 3D scene using `Three.js r128`.
- **Signature Controls:**
  - Sliders for joint angle, moment arm, external load, or muscle force vector.
  - Live readouts for mechanical advantage, net torque, joint reaction force, and stability threshold.
  - Preset postures or gait phases (for example, Heel Strike, Mid-Stance, Push-Off) that animate smoothly.

### 3. Math, AI & Control Sandbox

Best for Calculus, Linear Algebra, Signal Processing, Robotics Control (PID/DOB), and Machine Learning.

- **Core Visual:** Real-time 2D HiDPI HTML5 Canvas plot or vector field with gridlines, axes, and live numeric telemetry.
- **Signature Controls:**
  - **Time-Travel Scrubber:** Play, pause, step forward, and step backward through iterations (such as gradient descent steps, PID step response, or dynamic programming tables) while highlighting invariants.
  - **Slider to Failure:** Let the learner push learning rate, proportional gain, or step size past the stability boundary to observe overshoot or divergence firsthand.

### 4. Code & Language Drill Studio

Best for Python/C++ algorithms, Architecture patterns, IELTS Reading/Writing, and JLPT grammar/reading.

- **Core Visual:** Side-by-side Before/After comparison panels, interactive step-by-step execution tracer, or color-coded sentence/argument structure highlighter.
- **Signature Controls:**
  - Step-through state inspector (variables, pointers, or call stack) for code.
  - Toggleable clause/cohesion/register overlays and Band/Level upgrade comparisons for language study.

## Bilingual Teaching Guidelines (Thai + English)

When the learner asks in Thai:

- Write explanations, prompts, hints, and feedback in clear, natural Thai.
- Keep exact English technical, anatomical, clinical, or engineering terms inline (for example, `Depolarization`, `Moment Arm`, `Upper Motor Neuron`, `Overshoot`) rather than awkward literal translations.
- Keep unit labels, variable symbols, and equations in standard international notation.
