async function carregarConversas() {
  const resposta = await fetch("http://127.0.0.1:8000/curation/conversations");
  const dados = await resposta.json();

  const container = document.getElementById("conversations");
  container.innerHTML = "";

  dados.forEach((item, index) => {
    const div = document.createElement("div");
    div.style.border = "1px solid #ccc";
    div.style.margin = "10px";
    div.style.padding = "10px";

    div.innerHTML = `
      <p><strong>Usuário:</strong> ${item.message}</p>
      <p><strong>Resposta:</strong> ${item.response}</p>
      <label>Está correta?
        <select id="status-${index}">
          <option value="sim">Sim</option>
          <option value="nao">Não</option>
        </select>
      </label><br>
      <label>Nova sugestão:
        <input type="text" id="suggestion-${index}" />
      </label><br>
      <button onclick="salvarCuradoria(${index}, '${item.id}')">Salvar</button>
    `;

    container.appendChild(div);
  });
}

async function salvarCuradoria(index, id) {
  const status = document.getElementById(`status-${index}`).value;
  const suggestion = document.getElementById(`suggestion-${index}`).value;

  const body = {
    id: id,
    status: status,
    suggestion: suggestion
  };

  await fetch("http://127.0.0.1:8000/curation/save", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });

  alert("Curadoria salva!");
}

carregarConversas();
