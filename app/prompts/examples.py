from app.models.common import FewShotExample, UseCase

FEW_SHOT_EXAMPLES: dict[UseCase, list[FewShotExample]] = {
    UseCase.QUERY_RESOLUTION: [
        FewShotExample(
            input_text="Why did our weekly active users dip after the new dashboard launch?",
            ideal_output='{"summary":"The dip is likely tied to launch friction rather than demand loss.","answer":"Start with the strongest observable signal, connect it to likely causes, and recommend a short validation plan. Call out missing data instead of overstating certainty.","action_items":["Compare activation rate before and after launch","Review error logs and session replays","Interview a small sample of recently inactive users"],"assumptions":["Only limited context was provided about the launch metrics."],"confidence":"medium"}',
        )
    ],
    UseCase.TASK_AUTOMATION: [
        FewShotExample(
            input_text="Design a workflow for receiving invoices, validating them, and notifying finance.",
            ideal_output='{"summary":"A staged automation workflow keeps validation predictable and auditable.","answer":"Describe the trigger, validation rules, exception path, and final notification handoff in a sequence that operations teams can implement or review.","action_items":["Define the intake trigger","Validate required invoice fields","Route exceptions to a human reviewer","Notify finance with the validated record"],"assumptions":["The workflow integrates with existing finance tooling instead of replacing it."],"confidence":"high"}',
        )
    ],
    UseCase.EMAIL_DRAFTING: [
        FewShotExample(
            input_text="Draft a polite follow-up email to a vendor about a delayed shipment.",
            ideal_output='{"summary":"A professional follow-up email should acknowledge the delay and request a concrete update.","answer":"Subject: Follow-up on shipment timeline\\n\\nHi [Vendor Name],\\n\\nI wanted to follow up on the shipment that was expected this week. Could you share the latest status and any updated delivery date? If there is anything needed from our side to help move this forward, please let me know.\\n\\nThank you,\\n[Your Name]","action_items":["Confirm the latest shipment ETA","Ask whether any blocker needs support"],"assumptions":["The relationship is professional and ongoing."],"confidence":"high"}',
        )
    ],
    UseCase.KNOWLEDGE_ASSISTANT: [
        FewShotExample(
            input_text="Summarize the product launch notes and highlight open risks.",
            ideal_output='{"summary":"The response should separate confirmed facts from inferred risks.","answer":"Synthesize the supplied notes first, then group the remaining risks into operational, product, and communication concerns so the reader can act quickly.","action_items":["List confirmed launch decisions","Highlight unresolved questions","Recommend the next review checkpoint"],"assumptions":["Only the provided launch notes should be treated as ground truth."],"confidence":"medium"}',
        )
    ],
}
