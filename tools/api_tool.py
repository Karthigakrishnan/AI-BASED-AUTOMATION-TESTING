import requests

class APITool:

    def execute(self, data):
        action = data.get("action")
        url = data.get("url", "https://jsonplaceholder.typicode.com/posts")
        payload = data.get("data", {})

        print(f"[APITool] Executing {action} on {url}")

        try:
            if action == "call_api":
                response = requests.get(url)
                return {
                    "tool": "api_tool",
                    "status": "success",
                    "response_code": response.status_code,
                    "body": response.json()
                }
        except Exception as e:
            return {
                "tool": "api_tool",
                "status": "failure",
                "error": str(e)
            }

        return {
            "tool": "api_tool",
            "status": "unknown_action"
        }
