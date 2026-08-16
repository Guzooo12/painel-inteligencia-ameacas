from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates


rotas = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory="app/templates")


@rotas.get("/")
def exibir_painel(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )
