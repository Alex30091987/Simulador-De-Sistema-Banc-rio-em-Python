
# Sistema Bancário Simulado (Python + Tkinter)

Pequeno sistema bancário **didático**, desenvolvido em Python com interface gráfica usando Tkinter.

## Recursos principais

- Cadastro de clientes (nome, CPF)
- Criação de contas bancárias para cada cliente
- Operações básicas:
  - Depósito
  - Saque
  - Transferência entre contas
- Visão geral com:
  - Total de clientes
  - Total de contas
  - Saldo total no "banco"
  - Lista dos últimos movimentos
- Simulador de poupança / projeção de resultados:
  - Escolha uma conta como base
  - Informe aporte mensal, taxa de juros ao mês (%) e número de meses
  - O sistema calcula:
    - Saldo futuro projetado
    - Total aportado
    - Juros estimados ganhos

## Tecnologias utilizadas

- Python 3.x
- Tkinter (GUI nativa do Python)
- Dataclasses (modelagem de domínio)

## Como executar

1. Certifique-se de ter o **Python 3** instalado.
2. Extraia o `.zip` em uma pasta.
3. No terminal, dentro da pasta do projeto, execute:

```bash
python main.py
```

(No Windows, pode ser `py main.py` dependendo da instalação.)

Não há dependências externas, apenas a biblioteca padrão do Python.
