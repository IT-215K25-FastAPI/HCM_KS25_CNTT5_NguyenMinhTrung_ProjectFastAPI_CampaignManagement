"""Cơ chế chống brute-force đăng nhập (mức demo) - CHỈ CẢNH BÁO, KHÔNG KHÓA.

Logic đơn giản:
- Đếm số lần đăng nhập SAI theo từng cặp (email + IP) trong một khoảng thời gian.
- Sai quá MAX_ATTEMPTS lần trong WINDOW_SECONDS -> KHÔNG khóa tài khoản,
  chỉ báo cho login biết để hiển thị THÔNG BÁO CẢNH BÁO (warning) cho user.
- Đăng nhập đúng -> reset bộ đếm.

Dữ liệu lưu trong RAM (thread-safe bằng Lock), sẽ reset khi restart server.
"""
import time
from threading import Lock


class LoginRateLimiter:
    def __init__(self, max_attempts: int = 5, window_seconds: int = 15):
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._lock = Lock()
        self._data: dict[str, dict] = {}

    def _key(self, email: str, ip: str) -> str:
        return f"{email.lower()}|{ip}"

    def _cleanup(self, key: str) -> None:
        """Xóa bản ghi cũ ngoài cửa sổ thời gian (tự reset bộ đếm)."""
        data = self._data.get(key)
        if data and (time.time() - data["first_attempt"]) > self.window_seconds:
            del self._data[key]

    def failure_count(self, email: str, ip: str) -> int:
        with self._lock:
            self._cleanup(self._key(email, ip))
            return self._data.get(self._key(email, ip), {}).get("count", 0)

    def exceeded(self, email: str, ip: str) -> bool:
        """Đã vượt ngưỡng số lần sai cho phép trong cửa sổ thời gian chưa."""
        return self.failure_count(email, ip) >= self.max_attempts

    def record_failure(self, email: str, ip: str) -> None:
        with self._lock:
            key = self._key(email, ip)
            now = time.time()
            self._cleanup(key)
            data = self._data.get(key, {"count": 0, "first_attempt": now})
            data["count"] += 1
            self._data[key] = data

    def record_success(self, email: str, ip: str) -> None:
        with self._lock:
            self._data.pop(self._key(email, ip), None)

    def reset(self) -> None:
        """Xóa toàn bộ trạng thái (dùng khi test)."""
        with self._lock:
            self._data.clear()


# Instance dùng chung toàn app: 5 lần sai trong 15 giây -> hiện cảnh báo
login_rate_limiter = LoginRateLimiter(max_attempts=5, window_seconds=15)

