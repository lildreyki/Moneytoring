# Moneytoring — Dashboard de Faturas de Cartão de Crédito

Dashboard interativo, 100% front-end (HTML/CSS/JS puro), para consolidar e consultar
gastos mensais de múltiplos cartões de crédito a partir de uma planilha `.xlsx`.

Sem backend, sem banco de dados: você abre o arquivo no navegador, envia sua planilha
e todo o processamento acontece localmente, no seu próprio computador.

## Funcionalidades

- **Upload de planilha `.xlsx` direto no site** — sem precisar de servidor. Cada aba da
  planilha vira um "banco" no dashboard. Abas com nomes que não são bancos (ex: `@`, `#`)
  são ignoradas automaticamente.
- **Filtros interativos** por banco e por pessoa (`BY`), além de busca por descrição.
- **KPIs**: total do filtro atual, maior fatura, quem mais gastou, e quanto ainda falta
  pagar em parcelas futuras.
- **Cronograma de vencimentos**: agrupa os cartões pela data de vencimento, mostrando
  quanto será necessário em caixa em cada data.
- **Gráficos** de gasto por banco e por pessoa (SVG/CSS puro — sem dependências externas
  de gráficos, então funciona mesmo offline).
- **Maiores gastos por descrição** — útil para ver, por exemplo, quanto foi gasto em Uber
  somando todos os cartões do mês.
- **Parcelas em aberto** — destaca compras parceladas (ex: `2/10`) e calcula quanto ainda
  será cobrado nos próximos meses.
- **Tabela completa** de transações, ordenável por qualquer coluna.
- **Exportação em PDF** do filtro atual (por pessoa e/ou banco), com data de vencimento
  de cada cartão incluída no relatório.

## Como usar

1. Abra o arquivo `index.html` em qualquer navegador (duplo clique já funciona).
2. Clique em **"Enviar planilha (.xlsx)"** e selecione o seu arquivo.
3. Use os filtros de banco/pessoa e a busca para explorar os dados.
4. Clique em **"Baixar PDF"** para exportar um relatório do filtro atual.

### Formato esperado da planilha

Cada aba (exceto `@`, `#` ou outras que não sejam nomes de banco) deve seguir o padrão:

| Linha | Conteúdo |
|---|---|
| 1 | Data de vencimento da fatura (célula A1, como data) |
| 2 | (Opcional) Nome do banco |
| 3 | Cabeçalho: `INSTALLMENTS \| BY \| DESCRIPTION \| PRICE` |
| 4+ | Lançamentos: parcela (ex: `2/10`, `*` para assinatura, ou vazio para à vista), pessoa, descrição, valor |
| última | Linha `Total` com o valor total da fatura |

## Publicar no GitHub Pages (opcional)

Depois de subir este repositório para o GitHub:

1. Vá em **Settings → Pages**.
2. Em "Source", selecione a branch `main` e a pasta `/ (root)`.
3. Salve — em alguns minutos o dashboard estará disponível em
   `https://seu-usuario.github.io/nome-do-repo/`.

> ⚠️ Como qualquer pessoa com o link poderá acessar a página (e o processamento é local,
> os dados da planilha não saem do seu navegador), mas evite subir planilhas com dados
> reais para dentro do repositório se ele for público.

## Estrutura do projeto

```
.
├── index.html        # Dashboard completo (abrir este arquivo no navegador)
├── tools/
│   └── generate_pdfs.py   # Script opcional em Python para gerar PDFs por pessoa
│                          # a partir de um data.json (uso server-side / linha de comando)
├── README.md
└── .gitignore
```

## Tecnologias

- HTML, CSS e JavaScript puro (sem framework)
- [SheetJS (xlsx)](https://sheetjs.com/) — leitura da planilha no navegador
- [jsPDF](https://github.com/parallax/jsPDF) + [jsPDF-AutoTable](https://github.com/simonbengtsson/jsPDF-AutoTable) — exportação em PDF
- Gráficos e ícones feitos à mão em SVG/CSS (sem biblioteca de gráficos)

## Licença

Distribuído sob a licença MIT — veja [LICENSE](LICENSE).
