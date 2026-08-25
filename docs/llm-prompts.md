# LLM prompts and controls

The prompt templates are in `backend/app/prompts/templates.py`:

- Resume extraction: returns `ResumeProfile` JSON from explicit resume facts.
- Job extraction: returns `JobRequirements` JSON; weights must total exactly 100.
- Requirement matching: returns `RequirementMatchInput` JSON for one requirement/resume pair.

All schemas use Pydantic validation with `extra="forbid"` for LLM payloads. The adapter requests JSON, runs at temperature 0, retries one malformed/schema-invalid response with a repair instruction, and returns a safe service error for provider failures.

The prompts prohibit invented evidence and inference from protected attributes, personality, or education alone. The backend independently enforces the important guarantees:

- The requirement ID must match the requirement being evaluated.
- Each positive quote must exist in the original extracted text.
- It must also include a deterministic relevant signal for the claimed direct, equivalent, or transferable status.
- The source section is derived from the resume, not supplied by the model.
- The model’s free-text interpretation is neither displayed nor used in scoring.
