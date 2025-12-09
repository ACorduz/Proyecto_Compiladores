from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Route:
    method: str            # HTTP method e.g. GET, POST
    path: str              # route path, e.g. /users/{id}
    func_name: str         # function name in source
    file: str              # filepath
    line: int              # line number where defined
    func_args: List[str]   # argument names of the function (to check param usage)

    def key(self):
        return (self.method.upper(), self.path)
