# IC — Endometriose e GLENDA

Repositório da iniciação científica para organizar a análise do dataset GLENDA, os experimentos e a documentação do projeto.

## Estrutura

- `data/`: instruções para obter os dados; imagens e dados originais não devem ser enviados ao Git.
- `notebooks/`: notebooks numerados para as etapas de análise.
- `src/`: funções reutilizáveis de carregamento, extração de características e avaliação.
- `resultados/figuras/`: gráficos exportados pelos notebooks.
- `resultados/tabelas/`: tabelas e CSVs com resultados.
- `docs/`: notas sobre o GLENDA, tabela de literatura e cronograma.

## Ambiente

Use Python 3.10 ou superior, crie um ambiente virtual e instale as dependências:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Fluxo planejado

1. Contar as classes.
2. Verificar o formato das imagens.
3. Analisar cores e brilho.
4. Analisar a quantidade de imagens por vídeo.
5. Identificar imagens repetidas.
6. Analisar máscaras e lesões.
7. Comparar Kaggle e GLENDA.
8. Avaliar modelos e estratégias de divisão dos dados (etapa posterior).

> Respeite as condições de acesso, uso e citação definidas pelos responsáveis pelo GLENDA e pela orientadora. Não versione imagens ou outros dados restritos.
