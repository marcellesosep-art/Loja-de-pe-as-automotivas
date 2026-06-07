import sqlite3

# Conecta ao banco de dados (se o arquivo não existir, ele cria)
conexao = sqlite3.connect("loja_auto_pecas.db")
cursor = conexao.cursor()

# Cria a tabela de peças com compatibilidade de carros
cursor.execute("""
CREATE TABLE IF NOT EXISTS pecas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT NOT NULL,
    nome TEXT NOT NULL,
    marca TEXT NOT NULL,
    carro_compativel TEXT NOT NULL,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL
)
""")

conexao.commit()
conexao.close()
print("Banco de dados e tabela criados com sucesso!")