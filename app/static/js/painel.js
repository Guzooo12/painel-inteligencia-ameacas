const formulario = document.querySelector("#formulario-consulta");
const tipo = document.querySelector("#tipo");
const valor = document.querySelector("#valor");
const ajuda = document.querySelector("#ajuda-campo");
const botaoConsultar = document.querySelector("#botao-consultar");
const botaoAtualizar = document.querySelector("#atualizar-historico");
const mensagem = document.querySelector("#mensagem");
const resultado = document.querySelector("#resultado");
const historico = document.querySelector("#historico");

const configuracaoCampos = {
    ip: { placeholder: "Ex.: 8.8.8.8", ajuda: "Informe um endereço IPv4 ou IPv6." },
    dominio: { placeholder: "Ex.: exemplo.com", ajuda: "Informe o domínio sem http:// ou caminho." },
    hash: { placeholder: "MD5, SHA-1 ou SHA-256", ajuda: "Informe somente o hash do arquivo." },
};

tipo.addEventListener("change", () => {
    const configuracao = configuracaoCampos[tipo.value];
    valor.placeholder = configuracao.placeholder;
    ajuda.textContent = configuracao.ajuda;
});

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    ocultarMensagem();
    resultado.hidden = true;
    alterarCarregamento(true);

    try {
        const resposta = await fetch("/api/consultas", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ tipo: tipo.value, valor: valor.value }),
        });
        const dados = await resposta.json();
        if (!resposta.ok) {
            throw new Error(dados.detail || "Não foi possível realizar a consulta.");
        }
        exibirResultado(dados);
        await carregarHistorico();
    } catch (erro) {
        exibirMensagem(erro.message);
    } finally {
        alterarCarregamento(false);
    }
});

botaoAtualizar.addEventListener("click", carregarHistorico);

function alterarCarregamento(carregando) {
    botaoConsultar.disabled = carregando;
    botaoConsultar.textContent = carregando ? "Consultando..." : "Consultar";
}

function exibirMensagem(texto) {
    mensagem.textContent = texto;
    mensagem.hidden = false;
}

function ocultarMensagem() {
    mensagem.textContent = "";
    mensagem.hidden = true;
}

function exibirResultado(dados) {
    resultado.replaceChildren();

    const cabecalho = criarElemento("div", "cabecalho-resultado");
    const identificacao = criarElemento("div");
    identificacao.append(
        criarElemento("p", "rotulo", dados.tipo.toUpperCase()),
        criarElemento("h2", "indicador", dados.indicador),
    );
    cabecalho.append(identificacao, criarSeloEstado(dados.estado));
    resultado.append(cabecalho);

    if (dados.id) {
        resultado.append(criarAreaBriefing(dados.id));
    }

    const grade = criarElemento("div", "grade-detalhes");
    grade.append(
        criarDetalhe("Fonte", dados.fonte),
        criarDetalhe("Evidências retornadas", String(dados.quantidade_evidencias)),
        criarDetalhe("Consultado em", formatarData(dados.consultado_em)),
    );

    Object.entries(dados.detalhes || {}).forEach(([chave, conteudo]) => {
        grade.append(criarDetalhe(formatarChave(chave), formatarConteudo(conteudo)));
    });
    resultado.append(grade);

    if (dados.erro) {
        resultado.append(criarElemento("p", "mensagem", dados.erro));
    }

    if (dados.pulses?.length) {
        resultado.append(criarElemento("h3", "", "Evidências em destaque"));
        dados.pulses.forEach((pulse) => resultado.append(criarPulse(pulse)));
    } else if (dados.estado === "sem_evidencias") {
        resultado.append(criarElemento(
            "p",
            "estado-vazio",
            "O OTX não apresentou pulses para este indicador. Isso não é uma garantia de segurança.",
        ));
    }

    resultado.hidden = false;
}

function criarAreaBriefing(consultaId) {
    const area = criarElemento("section", "area-briefing");
    const cabecalho = criarElemento("div", "cabecalho-briefing");
    const textos = criarElemento("div");
    textos.append(
        criarElemento("p", "rotulo", "RESUMO OPCIONAL"),
        criarElemento("h3", "", "Briefing para o cliente"),
    );
    const botao = criarElemento("button", "botao-briefing", "Gerar briefing com IA");
    botao.type = "button";
    const conteudo = criarElemento(
        "p",
        "texto-briefing estado-vazio",
        "O briefing será criado somente quando você solicitar.",
    );

    botao.addEventListener("click", async () => {
        botao.disabled = true;
        botao.textContent = "Gerando...";
        conteudo.className = "texto-briefing estado-vazio";
        conteudo.textContent = "Analisando os dados objetivos da consulta...";
        try {
            const resposta = await fetch(`/api/consultas/${consultaId}/briefing`, {
                method: "POST",
            });
            const dados = await resposta.json();
            if (!resposta.ok) {
                throw new Error(dados.detail || "Não foi possível gerar o briefing.");
            }
            conteudo.className = "texto-briefing";
            conteudo.textContent = dados.briefing;
            botao.textContent = "Gerar novamente";
        } catch (erro) {
            conteudo.className = "texto-briefing erro-briefing";
            conteudo.textContent = erro.message;
            botao.textContent = "Tentar novamente";
        } finally {
            botao.disabled = false;
        }
    });

    cabecalho.append(textos, botao);
    area.append(cabecalho, conteudo);
    return area;
}

function criarPulse(pulse) {
    const elemento = criarElemento("div", "pulse");
    elemento.append(criarElemento("h3", "", pulse.nome));
    if (pulse.descricao) {
        elemento.append(criarElemento("p", "", pulse.descricao));
    }
    if (pulse.tags?.length) {
        elemento.append(criarElemento("span", "tags", pulse.tags.slice(0, 8).join(" · ")));
    }
    return elemento;
}

async function carregarHistorico() {
    historico.replaceChildren(criarElemento("p", "estado-vazio", "Carregando histórico..."));
    try {
        const resposta = await fetch("/api/consultas?limite=20");
        const consultas = await resposta.json();
        if (!resposta.ok) {
            throw new Error("Não foi possível carregar o histórico.");
        }

        historico.replaceChildren();
        if (!consultas.length) {
            historico.append(criarElemento("p", "estado-vazio", "Nenhuma consulta realizada."));
            return;
        }

        consultas.forEach((consulta) => {
            const botao = criarElemento("button", "linha-historico");
            botao.type = "button";
            const identificacao = criarElemento("div");
            identificacao.append(
                criarElemento("span", "tipo-historico", consulta.tipo),
                criarElemento("strong", "indicador", consulta.indicador),
                criarElemento("span", "data-historico", formatarData(consulta.consultado_em)),
            );
            botao.append(identificacao, criarSeloEstado(consulta.estado));
            botao.addEventListener("click", () => {
                exibirResultado(consulta);
                window.scrollTo({ top: 0, behavior: "smooth" });
            });
            historico.append(botao);
        });
    } catch (erro) {
        historico.replaceChildren(criarElemento("p", "mensagem", erro.message));
    }
}

function criarSeloEstado(estado) {
    const textos = {
        evidencias_encontradas: "Evidências encontradas",
        sem_evidencias: "Sem evidências",
        indisponivel: "Indisponível",
    };
    const classes = {
        evidencias_encontradas: "com-evidencias",
        sem_evidencias: "sem-evidencias",
        indisponivel: "indisponivel",
    };
    return criarElemento("span", `selo-estado ${classes[estado]}`, textos[estado]);
}

function criarDetalhe(rotulo, conteudo) {
    const elemento = criarElemento("div", "detalhe");
    elemento.append(
        criarElemento("span", "", rotulo),
        criarElemento("strong", "", conteudo),
    );
    return elemento;
}

function criarElemento(tag, classe = "", texto = "") {
    const elemento = document.createElement(tag);
    if (classe) elemento.className = classe;
    if (texto !== "") elemento.textContent = texto;
    return elemento;
}

function formatarData(data) {
    return new Intl.DateTimeFormat("pt-BR", {
        dateStyle: "short",
        timeStyle: "short",
    }).format(new Date(data));
}

function formatarChave(chave) {
    return chave.replaceAll("_", " ").replace(/^./, (letra) => letra.toUpperCase());
}

function formatarConteudo(conteudo) {
    if (typeof conteudo === "boolean") return conteudo ? "Sim" : "Não";
    if (typeof conteudo === "object") return JSON.stringify(conteudo);
    return String(conteudo);
}

carregarHistorico();
