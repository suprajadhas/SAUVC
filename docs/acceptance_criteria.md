# SAUVC 2027 Acceptance Criteria

**Source:** Rulebook v2027.4.1
**Purpose:** Objective, testable criteria that must be met before advancing to the next development phase.

---

## 1. Phase-Gate Acceptance Rules

No phase may begin until the previous phase's acceptance criteria are met and recorded in `docs/project_progress.md`.

- Phase 1 (Rulebook & Requirements) → Phase 2 (Architecture): rulebook analysis docs complete and reviewed.
- Phase 3 (Dataset Inspection) → Phase 4 (Dataset Preparation): dataset inspection report complete; class gaps documented.
- Phase 4 → Phase 5 (Preprocessing): annotation validation passes; class mapping documented (no auto-mapping).
- Phase 5 → Phase 6 (Gate Detection): preprocessing config identical for train/inference; verified gate annotations available.
- Phase 6 → Phase 7 (Gate Validation): gate complete/incomplete classification tested; false positives/negatives measured.
- Phase 7 → Phase 8 (Training): dataset mapping + annotation validation complete; no training before this.
- Phase 8 → Phase 9 (ONNX Export): best.pt and last.pt produced; evaluation report saved.
- Phase 9 → Phase 10 (VS Code Inference): best.onnx validated against PyTorch; numerical comparison report saved.
- Phase 10 → Phase 11 (Video/Camera): image inference working; video and camera tested with error handling.
- Phase 11 → Phase 12 (Deployment Package): package transferable; reproducible transfer procedure documented.
- Phase 12 → Phase 13 (Additional Objects): package validated; additional classes added with same output format.
- Phase 13 → Phase 14 (Mission Controller): state machine implemented; guarded transitions tested.
- Phase 14 → Phase 15 (ROS2): nodes defined; message interfaces specified.
- Phase 15 → Phase 16 (Hardware Prep): onboard inference prepared; no hardware claim without tests.
- Phase 16 → Phase 17 (Final Validation): full pipeline tested; limitations documented.

---

## 2. Per-Acceptance-Criteria Details

### AC-1: Rulebook analysis
- [ ] `docs/rulebook_analysis.md` created with full SAUVC 2027 task breakdown.
- [ ] `docs/mission_requirements.md` created.
- [ ] `docs/competition_stage_mapping.md` created.
- [ ] `docs/mission_state_machine.md` created.
- [ ] `docs/acceptance_criteria.md` created.
- [ ] Rulebook version 2027.4.1 cited; no requirements invented.

### AC-2: Dataset inspection
- [ ] `jack-www/sauvc-v1` configuration(s) inspected without full download.
- [ ] Splits (train/val/test), counts, image dimensions, annotation format documented.
- [ ] License (MIT) confirmed.
- [ ] Storage requirement (38 GB) documented; no full download without permission.
- [ ] Class gaps vs six target classes documented (no native red_ball/blue_ball/gate_left/gate_right/red_drum/blue_drum).

### AC-3: Dataset preparation
- [ ] Annotation validation tool checks every bbox and class.
- [ ] Class mapping documented; no automatic gate→gate_left/gate_right or drum→red_drum/blue_drum mapping.
- [ ] Colour source identified (metadata join required).
- [ ] Invalid/missing/duplicate annotation reports generated.
- [ ] Train/val/test split preservation (layout-aware) verified.

### AC-4: Preprocessing
- [ ] Resize, aspect-ratio preservation, normalization, RGB/BGR handling implemented.
- [ ] Same config used for training and inference (hash-checked equality).
- [ ] No colour-destroying transforms applied without effect evaluation.
- [ ] Before/after comparison and preprocessing report generated.

### AC-5: Gate detection (first priority)
- [ ] Gate component detection (left/right post, top bar, opening).
- [ ] Colour verification (left red/black, right green/black per rulebook figure 11).
- [ ] Complete/incomplete gate classification.
- [ ] Gate centre and alignment_error_x computed with documented sign convention.
- [ ] Two posts ≠ automatic complete gate (separate verification stage).

### AC-6: Training
- [ ] best.pt and last.pt produced (Colab).
- [ ] Training, validation, test results kept separate.
- [ ] Loss, precision, recall, mAP50, mAP50-95 graphs saved.
- [ ] Confusion matrix and per-class metrics saved.
- [ ] No 100% accuracy claim; only actually-calculated metrics reported.

### AC-7: ONNX export
- [ ] best.onnx exported from best.pt.
- [ ] ONNX graph structurally validated.
- [ ] ONNX Runtime loads model; input/output shape and dtype verified.
- [ ] PyTorch vs ONNX numerical comparison on same inputs.
- [ ] Detection, confidence, and bounding-box consistency compared.
- [ ] Export not deemed successful on file generation alone.

### AC-8: VS Code inference
- [ ] best.onnx loaded via ONNX Runtime (no Colab path dependency).
- [ ] Class names and preprocessing config loaded from package.
- [ ] Confidence threshold + NMS applied; boxes decoded correctly.
- + Bounding boxes, class names, confidence displayed and saved.
- [ ] Image, multiple-image, video, live-camera input supported.
- [ ] RGB/BGR, resize, normalization, tensor layout, coordinate scaling verified.

### AC-9: Deployment package
- [ ] `deployment_package/` contains best.onnx, classes.yaml, preprocessing.yaml, model_config.yaml, inference.yaml, model_metadata.json, requirements.txt, README.md, validation_report.json.
- [ ] Transfer procedure documented; works without Colab runtime.
- [ ] Dependency list exact; Windows PowerShell install commands provided.

### AC-10: Additional objects
- [ ] Balls, drums, flares implemented as independently testable modules.
- [ ] Consistent class mappings, thresholds, output formats.
- [ ] Unsupported categories documented with data/annotation requirements.

### AC-11: Mission controller
- [ ] State machine matches `docs/mission_state_machine.md`.
- [ ] Guarded transitions enforced (Navigation first).
- [ ] Sensor health checks, confidence checks, timeouts, invalid-detection handling.
- [ ] Emergency stop / safe-stop tested.
- [ ] No blind forward command on visual detection alone.

### AC-12: ROS2
- [ ] Camera input, ONNX inference, detection publisher, mission controller nodes specified.
- [ ] Message definitions created.
- [ ] Health monitoring and safe-stop interface specified.
- [ ] ROS2 communication separate from low-level motor control.

### AC-13: Testing
- [ ] Unit + integration tests for dataset, preprocessing, gate, ONNX, mission.
- [ ] Positive, negative, edge-case tests included.
- [ ] Real dataset samples used where available; synthetic tests clearly identified.
- [ ] No synthetic-data claim presented as real underwater validation.

---

## 3. Evidence Requirements

Each acceptance criterion must be accompanied by:
- File(s) created/modified.
- Command(s) executed.
- Actual test results (pass/fail with numbers).
- Errors encountered and resolution.
- Remaining limitations.

---

## 4. Prohibited Claims

The following must NOT be claimed without evidence:
- 100% detection accuracy.
- Training success without execution evidence (loss curves, metrics).
- ONNX correctness without PyTorch/ONNX comparison.
- Live camera functionality without camera test.
- Hardware integration without actual hardware tests.
- Real underwater validation from synthetic dataset.
- Dataset class support that does not exist (no auto-mapping).
