import re

def anonimizar_texto(texto: str) -> str:
    # Remove CPFs (formato 000.000.000-00)
    texto = re.sub(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", "[CPF]", texto)
    
    # Remove datas (formato dd/mm/aaaa ou dd-mm-aaaa)
    texto = re.sub(r"\b\d{2}[/-]\d{2}[/-]\d{4}\b", "[DATA]", texto)

    # Remove telefones
    texto = re.sub(r"\(?\d{2}\)?\s?\d{4,5}-\d{4}", "[TELEFONE]", texto)

    # Remove e-mails
    texto = re.sub(r"\b\S+@\S+\.\S+\b", "[EMAIL]", texto)

    # Remove CEPs
    texto = re.sub(r"\b\d{5}-\d{3}\b", "[CEP]", texto)

    return texto
