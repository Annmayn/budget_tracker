import { useEffect, useRef, useState } from 'react'
import type { MouseEvent, PointerEvent } from 'react'
import { flushSync } from 'react-dom'
import { moveTo } from './order.ts'

const HOLD_MS = 250
// Moving further than this before the hold is over is a scroll, not a drag.
const HOLD_SLOP = 8

type Press = {
  id: number
  pointerId: number
  x: number
  y: number
  timer: number
  /** The order so far, or null until the tile has been held long enough. */
  order: number[] | null
}

/**
 * Hold and drag to reorder the children of a grid, which are in the order of `ids`.
 * While dragging only the CSS `order` changes, because a touch ends when its element moves
 * in the document.
 */
export function useDragOrder(
  ids: number[],
  disabled: boolean,
  onDrop: (id: number, ids: number[]) => void,
) {
  const gridRef = useRef<HTMLUListElement>(null)
  const press = useRef<Press | null>(null)
  const dropped = useRef(false)
  const [drag, setDrag] = useState<{ id: number; order: number[] } | null>(null)

  useEffect(() => {
    const grid = gridRef.current
    // React's own listener is passive, so it could not stop the page from scrolling.
    function keepPageStill(event: TouchEvent) {
      if (press.current !== null && press.current.order !== null) event.preventDefault()
    }
    grid?.addEventListener('touchmove', keepPageStill, { passive: false })
    return () => {
      grid?.removeEventListener('touchmove', keepPageStill)
      if (press.current !== null) window.clearTimeout(press.current.timer)
      press.current = null
    }
  }, [])

  /** A category that was still being saved can arrive during a drag. It goes last. */
  function withNewIds(order: number[]): number[] {
    return [...order, ...ids.filter((id) => !order.includes(id))]
  }

  function release() {
    if (press.current !== null) window.clearTimeout(press.current.timer)
    press.current = null
    setDrag(null)
  }

  function handleDown(event: PointerEvent, id: number) {
    dropped.current = false
    if (disabled || press.current !== null || event.button !== 0) return
    const { pointerId, clientX: x, clientY: y } = event
    const started: Press = { id, pointerId, x, y, order: null, timer: 0 }
    started.timer = window.setTimeout(() => {
      started.order = ids
      setDrag({ id, order: ids })
      gridRef.current?.setPointerCapture(pointerId)
    }, HOLD_MS)
    press.current = started
  }

  function handleMove(event: PointerEvent) {
    const current = press.current
    if (current === null || event.pointerId !== current.pointerId) return
    const { clientX: x, clientY: y } = event
    if (current.order === null) {
      if (Math.hypot(x - current.x, y - current.y) > HOLD_SLOP) release()
      return
    }
    const over = [...(gridRef.current?.children ?? [])].findIndex((child) => {
      const box = child.getBoundingClientRect()
      return x >= box.left && x <= box.right && y >= box.top && y <= box.bottom
    })
    if (over === -1 || ids[over] === current.id) return
    const oldOrder = withNewIds(current.order)
    const order = moveTo(oldOrder, current.id, oldOrder.indexOf(ids[over]))
    current.order = order
    // The next move measures the tiles, so they have to be in their new places by then.
    flushSync(() => setDrag({ id: current.id, order }))
  }

  function handleUp(event: PointerEvent) {
    const current = press.current
    if (current === null || event.pointerId !== current.pointerId) return
    release()
    if (current.order === null) return
    dropped.current = true
    const order = withNewIds(current.order)
    if (order.some((id, index) => id !== ids[index])) onDrop(current.id, order)
  }

  // A mouse that leaves before the hold is over is not captured yet, so its release would
  // go unnoticed. During a drag it is captured, and this is not called.
  function handleLeave(event: PointerEvent) {
    const current = press.current
    if (event.pointerId === current?.pointerId && current.order === null) release()
  }

  function handleCancel(event: PointerEvent) {
    if (event.pointerId === press.current?.pointerId) release()
  }

  return {
    drag: drag && { id: drag.id, order: withNewIds(drag.order) },
    handleDown,
    gridProps: {
      ref: gridRef,
      onPointerMove: handleMove,
      onPointerUp: handleUp,
      onPointerCancel: handleCancel,
      onPointerLeave: handleLeave,
      // The click that ends a drag must not open the tile. A click from the keyboard has
      // no detail, and always counts.
      onClickCapture: (event: MouseEvent) => {
        if (dropped.current && event.detail > 0) event.stopPropagation()
        dropped.current = false
      },
      // Android opens a menu on a long press, which would end the drag.
      onContextMenu: (event: MouseEvent) => {
        if (press.current !== null) event.preventDefault()
      },
    },
  }
}
