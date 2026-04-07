# Step-By-Step Plan

## Phase 1: Define portfolio metrics

1. Choose the metrics that matter across repositories.
2. Define readiness and quality score ranges.
3. Decide how layers should be represented.

## Phase 2: Build the metric dataset

1. Create one record per repository.
2. Capture automation, documentation, and integration scores.
3. Assign each repo to a portfolio layer.

## Phase 3: Implement the observatory

1. Validate score ranges and statuses.
2. Roll up averages by layer.
3. Export metrics tables and dashboards.

## Phase 4: Debug and verify

1. Add tests for invalid scores and malformed records.
2. Check that layer rollups match the source data.
3. Fix report formatting or logic gaps.

## Phase 5: Publish professionally

1. Write clear observability docs.
2. Commit generated outputs.
3. Push publicly and keep CI green.

## To-Do

- [x] define the portfolio metric schema
- [x] create a realistic cross-repo dataset
- [x] implement validation and exporter logic
- [x] add regression tests
- [x] publish the repository
