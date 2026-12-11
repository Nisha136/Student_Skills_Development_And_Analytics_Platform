# Career path selection HTTP 500 regression

The earlier implementation used dictionary-shaped roadmap rows but accessed them as object attributes in `/paths/current`. The latest build retains the correction: roadmap rows are read using dictionary keys. A regression test selects a career path, follows the redirect to `/paths/current`, and checks that the roadmap renders successfully.

The latest build also includes a SQLite migration that adds an `active` flag to modules and a `published` flag to career paths. Existing paths are reconciled to ten active modules without deleting historical module progress. The migration was tested against the previous 8 December database schema.
