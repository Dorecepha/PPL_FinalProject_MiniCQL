# Instructor feedback checklist

## Ready for the walkthrough

- [x] Run the [three-minute demo](instructor-demo.md) on synthetic stays.
- [x] Check that the missing-input example warns and the syntax error blocks results.
- [x] Verify all 11 preset cases and the 140-stay filter in a browser.
- [x] Install pinned packages in a separate Windows environment, generate the parser and run pytest.
- [x] Review [17 source findings](../evidence/stage1-audit-disposition.md) and record [39 implementation choices](../semantics/hidden_choices.md).
- [x] Consolidate the [evidence matrix](../evidence/README.md) and rerun mutation testing in WSL.

## Questions to record during feedback

| Ask | Instructor's answer | Follow-up |
| --- | --- | --- |
| Is the difference between missing input, unknown result and explicit default clear? | | |
| Should the final demo spend more time on ANTLR and the AST, formal semantics, or reference comparison? | | |
| Is keyword priority plus longest match acceptable for [0013](../decisions/0013-keyword-id-overlap.md)? | | |
| Is an explicitly labeled AI pilot sufficient for the assignment, or is a clinician response expected? | | |

## Claims for the report and presentation

1. **A language choice can change an answer.** When the final SIRS report
   defaults to false, two of six synthetic stays change from unknown to
   unflagged. The warning explains why refinement can fail. A fourth WBC
   criterion that becomes true later could flip stay-05 to flagged.
2. **A boundary can change the selected observations.** The 24-hour and
   12-hour endpoints give different definite answers on timed-01. They
   also produce three Only A results in the cached 140-stay comparison.
3. **Reference agreement has a scope.** On the same 140 demo stays, the
   reference variants match the pinned SIRS component scores and totals,
   and Sepsis-3 row presence and all 62 onset times. Shared upstream inputs
   and the lack of clinical validation limit what these results establish.

## Before final submission

- [ ] Record the instructor's answers and confirm the provisional P4–P6 and P9 numbering.
- [ ] Obtain project lead sign-off on the audit and resolve the scope of P10.
- [ ] Finalize the report and presentation using the agreed emphasis. Rehearse to the assessed time limit.
- [ ] Reconcile stacked PRs #7, #11, #12 and #13 with the integration branch. Include the AI review file and the demo fixture in the relevant changes.
- [ ] Obtain independent review, green CI and a final clean run on the submission commit.
