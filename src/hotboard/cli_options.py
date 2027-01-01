from typing import Annotated

import typer

from hotboard.types import OutputFormat

OutputFormatOption = Annotated[OutputFormat, typer.Option(help="输出格式")]
