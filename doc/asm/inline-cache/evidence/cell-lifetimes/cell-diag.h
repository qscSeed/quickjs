/* Unscored diagnostic hooks; private cell header remains 24 bytes. */
enum { IC_DIAG_CELL_LOAD, IC_DIAG_CELL_STORE };
enum { IC_DIAG_RECORD_LOCAL, IC_DIAG_OBSERVATION, IC_DIAG_ALLOCATION_BORROW,
       IC_DIAG_FEEDBACK_CLEAR, IC_DIAG_REPLACE, IC_DIAG_EVICT, IC_DIAG_RUNTIME_CLEAR,
       IC_DIAG_REASON_COUNT };
static void ic_diag_cell_allocated(JSRuntime *, JSICValidityCell *, unsigned);
static void ic_diag_cell_released(JSICValidityCell *, unsigned);
static void ic_diag_cell_freed(JSICValidityCell *, unsigned);
static void ic_diag_mega_cleared(JSICHandler *, unsigned);
static void ic_diag_cell_invalidated(JSICValidityCell *);
static void ic_diag_shape_invalidation(JSShape *, const char *, unsigned);
