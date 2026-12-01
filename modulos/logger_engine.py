"""
Motor de logging y gestión de colas thread-safe
"""

import threading
import queue
import time
<<<<<<< HEAD
=======
import os
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

__all__ = ['LoggerEngine']


class LoggerEngine:
<<<<<<< HEAD
    """Motor centralizado de logging con colas thread-safe y soporte de modo volátil en RAM."""

    _MAX_LOG_QUEUE = 5000

    def __init__(self):
        self._log_q: queue.Queue = queue.Queue(maxsize=self._MAX_LOG_QUEUE)
        self._write_q: dict = {}   # widget_id -> (widget, [mensajes])
        self._write_lock = threading.Lock()
        self._sniff_lock = threading.Lock()
        self._sniff_n = 0
        self._sniff_n_ui = 0
        self.modo_volatil: bool = True  # Por defecto no persiste nada en disco (anti-forense)

    def wipe_in_memory_logs(self):
        """Limpia y purga en memoria todas las colas de logs pendientes (anti-forense)."""
        with self._write_lock:
            self._write_q.clear()
        try:
            while not self._log_q.empty():
                self._log_q.get_nowait()
        except queue.Empty:
            pass

    def log(self, msg: str, tipo: str = "info"):
        """Añade mensaje a la cola de log global (descarta el más antiguo si está llena)."""
        ts = time.strftime("%H:%M:%S")
        item = (ts, msg, tipo)
        try:
            self._log_q.put_nowait(item)
        except queue.Full:
            try:
                self._log_q.get_nowait()
            except queue.Empty:
                pass
            try:
                self._log_q.put_nowait(item)
            except queue.Full:
                pass

    def write(self, widget, text):
        """Escribe en un widget de texto usando batching (cola)."""
        if widget is None:
            return
=======
    """Motor centralizado de logging con colas thread-safe."""

    def __init__(self):
        self._log_q: queue.Queue = queue.Queue()
        self._write_q: dict = {}   # widget_id -> (widget, [mensajes])
        self._write_lock = threading.Lock()
        self._sniff_n = 0
        self._sniff_n_ui = 0

    def log(self, msg: str, tipo: str = "info"):
        """Añade mensaje a la cola de log global."""
        ts = time.strftime("%H:%M:%S")
        self._log_q.put((ts, msg, tipo))

    def write(self, widget, text):
        """Escribe en un widget de texto usando batching (cola)."""
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        wid = id(widget)
        with self._write_lock:
            if wid not in self._write_q:
                self._write_q[wid] = (widget, [])
<<<<<<< HEAD
            buf = self._write_q[wid][1]
            # Limitar crecimiento sin control en memoria si la UI está bloqueada
            if len(buf) > 1000:
                del buf[:500]
            buf.append(text)
=======
            self._write_q[wid][1].append(text)

    @staticmethod
    def _count_lines(widget):
        """Cuenta líneas de un widget de texto de forma segura (tk.Text o CTkTextbox parchado)."""
        try:
            return int(widget.index("end-1c").split(".")[0])
        except Exception:
            return 0
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe

    @staticmethod
    def _trim_widget(widget, max_lines=200, keep_lines=150):
        """Elimina las primeras líneas si el widget supera max_lines."""
        try:
            total = int(widget.index("end-1c").split(".")[0])
            if total > max_lines:
                widget.delete("1.0", f"{total - keep_lines}.0")
        except Exception:
            pass

    def flush_queues(self, root, consola, sniff_count_widget=None):
        """Vacía colas de mensajes en la UI cada ciclo."""
<<<<<<< HEAD
=======
        # Vaciar cola de log global
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
        batch = []
        try:
            while not self._log_q.empty():
                batch.append(self._log_q.get_nowait())
                if len(batch) >= 40:   # máximo 40 líneas por ciclo
                    break
        except queue.Empty:
            pass

        if batch and consola:
<<<<<<< HEAD
            try:
                for ts, msg, tipo in batch:
                    consola.insert("end", f"[{ts}] ", "info")
                    consola.insert("end", msg + "\n", tipo)
                self._trim_widget(consola)
=======
            for ts, msg, tipo in batch:
                consola.insert("end", f"[{ts}] ", "info")
                consola.insert("end", msg + "\n", tipo)

            self._trim_widget(consola)
            try:
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
                consola.see("end")
            except Exception:
                pass

        # Vaciar colas de widgets individuales (_write)
        with self._write_lock:
            snapshot = list(self._write_q.items())
            self._write_q.clear()

<<<<<<< HEAD
        for _wid, (widget, msgs) in snapshot:
=======
        for wid, (widget, msgs) in snapshot:
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            try:
                texto = "".join(msgs)
                widget.insert("end", texto)
                self._trim_widget(widget)
<<<<<<< HEAD
                widget.see("end")
=======
                try:
                    widget.see("end")
                except Exception:
                    pass
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            except Exception:
                pass

        # Actualizar contador de paquetes si cambió
<<<<<<< HEAD
        with self._sniff_lock:
            sniff_n = self._sniff_n
        if sniff_n != self._sniff_n_ui and sniff_count_widget:
            self._sniff_n_ui = sniff_n
=======
        if self._sniff_n != self._sniff_n_ui and sniff_count_widget:
            self._sniff_n_ui = self._sniff_n
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
            try:
                sniff_count_widget.configure(text=f"{self._sniff_n_ui} pkts")
            except Exception:
                pass

    def increment_sniff_count(self):
<<<<<<< HEAD
        """Incrementa el contador de paquetes capturados de forma thread-safe."""
        with self._sniff_lock:
            self._sniff_n += 1

    def reset_sniff_count(self):
        """Resetea el contador de paquetes de forma thread-safe."""
        with self._sniff_lock:
            self._sniff_n = 0
            self._sniff_n_ui = 0
=======
        """Incrementa el contador de paquetes capturados."""
        self._sniff_n += 1

    def reset_sniff_count(self):
        """Resetea el contador de paquetes."""
        self._sniff_n = 0
        self._sniff_n_ui = 0
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
