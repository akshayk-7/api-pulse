import time
import httpx

async def check_endpoint(url: str, timeout_seconds: float=10.0) -> dict:
    start_time = time.perf_counter()

    try:
        async with httpx.AsyncClient(timeout=timeout_seconds) as client:
            response = await client.get(url)

        elapsed_ms = round((time.pref_conter() - start_time) * 1000,2) 
        is_success = 200 <= response.status_code < 400

        return {
            "status_code": response.status_code,
            "response_time_ms": elapsed_ms,
            "is_success": is_success,
            "error_message": None if is_success else f"HTTP {response.status_code}",

        }

    except httpx.TimeoutException:
        elapsed_ms = round((time.perf_counter() - start_time)* 1000,2)
        return {
            "status_code": None,
            "response_time_ms": elapsed_ms,
            "is_success": False,
            "error_message": f"Request time out after {timeout_seconds}",

        }
    
    except httpx.RequestError as exc:
        return {
            "status_code": None,
            "response_time_ms": None,
            "is_success": False,
            "error_message": f"Connection error: {exc}",
        }