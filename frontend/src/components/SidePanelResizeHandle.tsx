import { useRef, type PointerEvent } from 'react';
import { Box, Tooltip } from '@mui/material';
import DragIndicatorRounded from '@mui/icons-material/DragIndicatorRounded';
import { prekshaColors as c } from '@/theme';

/** Shared left-edge grip for the two contextual side panels. */
export function SidePanelResizeHandle({ label, width, onResize, breakpoint = 'md' }: {
  label: string; width: number; onResize: (width: number) => void; breakpoint?: 'md' | 'lg';
}) {
  const drag = useRef<{ pointer: number; x: number; width: number } | null>(null);
  function clamp(element: HTMLElement, next: number) {
    const available = element.closest('aside')?.parentElement?.clientWidth ?? 1000;
    return Math.max(280, Math.min(next, 680, available * .7));
  }
  function start(event: PointerEvent<HTMLElement>) {
    if (event.pointerType === 'mouse' && event.button !== 0) return;
    const actual = event.currentTarget.closest('aside')?.getBoundingClientRect().width ?? width;
    drag.current = { pointer: event.pointerId, x: event.clientX, width: actual };
    event.currentTarget.setPointerCapture(event.pointerId);
    onResize(clamp(event.currentTarget, actual));
    event.preventDefault();
  }
  function move(event: PointerEvent<HTMLElement>) {
    if (drag.current?.pointer !== event.pointerId) return;
    onResize(clamp(event.currentTarget, drag.current.width + drag.current.x - event.clientX));
  }
  function end(event: PointerEvent<HTMLElement>) {
    drag.current = null;
    if (event.currentTarget.hasPointerCapture(event.pointerId)) event.currentTarget.releasePointerCapture(event.pointerId);
  }
  return <Box role="separator" aria-label={label} aria-orientation="vertical" tabIndex={0}
    aria-valuenow={Math.round(width)} aria-valuemin={280} aria-valuemax={680}
    onPointerDown={start} onPointerMove={move} onPointerUp={end} onPointerCancel={end}
    onKeyDown={event => {
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      event.preventDefault();
      const actual = event.currentTarget.closest('aside')?.getBoundingClientRect().width ?? width;
      onResize(clamp(event.currentTarget, actual + (event.key === 'ArrowLeft' ? 24 : -24)));
    }}
    sx={{ display: { xs: 'none', [breakpoint]: 'block' }, position: 'absolute',
      left: -5, top: 0, bottom: 0, width: 10, zIndex: 5, cursor: 'col-resize', touchAction: 'none',
      outline: 'none', '&:hover .panel-grip, &:focus-visible .panel-grip': { bgcolor: c.softLavender, borderColor: c.dustyMauve } }}>
    <Tooltip title="Drag to resize" placement="left">
      <Box className="panel-grip" data-panel-grip sx={{ position: 'absolute', top: '50%', left: '50%',
        transform: 'translate(-50%, -50%)', width: 16, height: 38, borderRadius: 3,
        border: '1px solid', borderColor: c.sandBorder, bgcolor: 'white',
        display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
        <DragIndicatorRounded sx={{ fontSize: 14, color: c.mutedGrey, pointerEvents: 'none' }} />
      </Box>
    </Tooltip>
  </Box>;
}
