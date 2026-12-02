/* Unscored diagnostic hooks; private cell header remains 24 bytes. */
enum { IC_DIAG_CELL_LOAD, IC_DIAG_CELL_STORE };
static void ic_diag_cell_allocated(JSRuntime *, JSICValidityCell *, unsigned);
static void ic_diag_cell_released(JSICValidityCell *);
static void ic_diag_cell_freed(JSICValidityCell *);
static void ic_diag_cell_invalidated(JSICValidityCell *);
static void ic_diag_shape_invalidation(JSShape *, const char *, unsigned);
