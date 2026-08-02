from PySide6.QtCore import Qt, QEvent


class WindowResizeHandler:
    """
    Encapsulates frameless-window edge/corner resize logic.
    Installed as an event filter on the window and its child widgets,
    so mouse events near the edges trigger a native OS resize instead
    of being consumed by child widgets.
    """

    def __init__(self, window, margin: int = 6):
        self.window = window
        self.margin = margin

    def handle_event(self, event) -> bool:
        """Returns True if the event was consumed (resize started)."""
        if event.type() == QEvent.MouseMove:
            local_pos = self._map_event_pos(event)
            edge = self._get_resize_edge(local_pos)
            self._update_cursor(edge)
            return False

        if event.type() == QEvent.MouseButtonPress:
            if event.button() == Qt.LeftButton:
                local_pos = self._map_event_pos(event)
                edge = self._get_resize_edge(local_pos)
                if edge:
                    self._start_system_resize(edge)
                    return True

        return False

    def _map_event_pos(self, event):
        global_pos = event.globalPosition().toPoint()
        return self.window.mapFromGlobal(global_pos)

    def _get_resize_edge(self, pos):
        rect = self.window.rect()
        margin = self.margin

        on_left = pos.x() <= margin
        on_right = pos.x() >= rect.width() - margin
        on_top = pos.y() <= margin
        on_bottom = pos.y() >= rect.height() - margin

        if on_top and on_left:
            return "top_left"
        if on_top and on_right:
            return "top_right"
        if on_bottom and on_left:
            return "bottom_left"
        if on_bottom and on_right:
            return "bottom_right"
        if on_left:
            return "left"
        if on_right:
            return "right"
        if on_top:
            return "top"
        if on_bottom:
            return "bottom"
        return None

    def _update_cursor(self, edge):
        cursor_map = {
            "left": Qt.SizeHorCursor,
            "right": Qt.SizeHorCursor,
            "top": Qt.SizeVerCursor,
            "bottom": Qt.SizeVerCursor,
            "top_left": Qt.SizeFDiagCursor,
            "bottom_right": Qt.SizeFDiagCursor,
            "top_right": Qt.SizeBDiagCursor,
            "bottom_left": Qt.SizeBDiagCursor,
        }
        self.window.setCursor(cursor_map.get(edge, Qt.ArrowCursor))

    def _start_system_resize(self, edge):
        edge_map = {
            "left": Qt.Edge.LeftEdge,
            "right": Qt.Edge.RightEdge,
            "top": Qt.Edge.TopEdge,
            "bottom": Qt.Edge.BottomEdge,
            "top_left": Qt.Edge.TopEdge | Qt.Edge.LeftEdge,
            "top_right": Qt.Edge.TopEdge | Qt.Edge.RightEdge,
            "bottom_left": Qt.Edge.BottomEdge | Qt.Edge.LeftEdge,
            "bottom_right": Qt.Edge.BottomEdge | Qt.Edge.RightEdge,
        }
        edges = edge_map.get(edge)
        if edges is not None:
            self.window.windowHandle().startSystemResize(edges)