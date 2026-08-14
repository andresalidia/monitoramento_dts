async function atualizarLabels() {
  try {
    // Busca o arquivo JSON sem cache do navegador
    const response = await fetch('resultado.json?t=' + new Date().getTime());
    const dados = await response.json();

    // Mapeamento das chaves do JSON para os IDs dos elementos no HTML
    const cidades = {
      "Cuiabá": "cuiaba",
      "Rondonópolis": "rondonopolis",
      "Morena": "morena",
      "Caceres": "caceres",
      "Sorriso": "sorriso"
    };

    // Percorre cada cidade cadastrada
    for (const [nomeJson, slugHtml] of Object.entries(cidades)) {
      if (dados[nomeJson]) {
        const statusEl = document.getElementById(`status-${slugHtml}`);
        const dataEl = document.getElementById(`data-${slugHtml}`);
        const horaEl = document.getElementById(`hora-${slugHtml}`);

        if (statusEl) {
          statusEl.innerText = dados[nomeJson].Status;
          // Muda a cor do texto dependendo do status
          statusEl.style.color = dados[nomeJson].Status === "playing..." ? "#4ade80" : "#f87171";
        }

        if (dataEl) dataEl.innerText = dados[nomeJson].Data;
        if (horaEl) horaEl.innerText = dados[nomeJson].Hora;
      }
    }

  } catch (erro) {
    console.error('Erro ao carregar os dados do JSON:', erro);
  }
}

// Executa assim que abre a página
atualizarLabels();

// Atualiza as labels na tela a cada 10 segundos
setInterval(atualizarLabels, 10000);