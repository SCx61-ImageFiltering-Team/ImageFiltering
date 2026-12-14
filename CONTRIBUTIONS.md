# Team Contributions — ImageFiltering

This document defines each member's responsibility and the file(s) they are responsible for reviewing, improving, and pushing to GitHub.

The project is already integrated. Each assignment must be based on the existing implementation. Do not invent features, results, errors, or contributions.

## Team Assignments

| Team Member | Responsibility | Assigned File(s) |
|---|---|---|
| **Mohamed Labib Mohamed Fekry** (Team Leader) | Serial and Ray implementations, benchmark execution and analysis, integration, and final repository review. | `src/serial/image_filter.py`, `src/distributed/ray_filter.py`, `benchmarks/`, `README.md` |
| **Mohamed Mounir El-Sayed** | Review and document the MPI implementation: explain MPI initialization, image distribution across processes, processing, result handling, and how to run the MPI version. Make only necessary, tested improvements to the MPI code. | `src/distributed/mpi_filter.py`, `docs/MPI_GUIDE.md` |
| **Mohamed Nageh Abdullah** | Document technical issues that actually occurred, their causes, fixes, and verification. | `FAILURE_LOG.md` |
| **Mohamed Yasser El-Sisi** | Explain the system architecture, dataset flow, four filters, and Serial/MPI/Ray execution paths. | `docs/architecture.md` |
| **Mohamed Eid Zakaria** | Write a user guide for setup, launching Streamlit, uploading an image, viewing the four outputs, and downloading results. | `docs/USER_GUIDE.md` |
| **Mohamed Fares Mohamed** | Write a testing guide covering correctness checks, commands, comparisons, and verified outcomes. | `docs/TESTING.md` |

## Instructions for Each Member

1. Work only on the file(s) assigned to you.
2. Use the existing project as the source of truth.
3. Do not rewrite working code unnecessarily. Any code change must be tested.
4. Commit and push your assigned file(s) to the shared GitHub repository.
5. Tell the team leader when the push is complete.

## Git Workflow

Each member should use a separate branch and push only their assigned file(s). Example:

```bash
git switch -c contribution/your-name
git add path/to/your-assigned-file
git commit -m "Complete assigned project contribution"
git push -u origin contribution/your-name
```

Then open a Pull Request into `main`. The team leader will review and merge it.

## Important Notes

- The team leader retains responsibility for Serial/Ray integration, benchmark analysis, and the final release.
- Mohamed Mounir's MPI task is a real technical contribution, not just documentation. He should first understand and test the current MPI implementation before making changes.
- Documentation assignments describe the existing project and must match the actual code.
- If an assigned file already exists, review and improve it instead of creating a duplicate.
- Every member should be ready to explain their assigned contribution during the presentation.
