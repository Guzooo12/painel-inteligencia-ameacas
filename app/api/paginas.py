from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates


rotas = APIRouter(include_in_schema=False) #Rota para lidar com as páginas da aplicação
templates = Jinja2Templates(directory="app/templates") #Templates é uma instância de Jinja2Templates que aponta para o diretório "app/templates", onde os arquivos de template HTML estão localizados.


@rotas.get("/") #Rota para lidar com a página inicial da aplicação, quando o usuário acessa a raiz do site ("/"), essa função é chamada para exibir o painel principal.
def exibir_painel(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )

