# RJ Crime Analytics no Power BI Desktop

## Abrir e salvar como PBIX

1. Extraia todo o ZIP para uma pasta local com caminho curto, por exemplo `C:\Projetos`. Mantenha o arquivo `powerbi/RJ Crime Analytics.pbip` junto das pastas `.Report` e `.SemanticModel`.
2. Abra o `.pbip` em uma versão atualizada do Power BI Desktop. Se sua versão exigir ativação, vá a **Arquivo → Opções e configurações → Opções → Recursos de visualização**, habilite o formato de projeto PBIP e o formato de relatório aprimorado PBIR, se estiverem disponíveis, e reinicie o aplicativo.
3. Se os visuais aparecerem vazios na primeira abertura, use **Página Inicial → Atualizar**. O parâmetro `FonteDados` começa em `Carga original 2025`, com os dados derivados do SQL original incorporados às consultas do modelo.
4. Na **Visão Geral**, limpe os filtros de ano, mês, região e indicador. A carga original deve mostrar **965.208 boletins**, **12 meses** e **7 RISP**. O indicador padrão é Boletins de ocorrência. Em **Tipos de Ocorrência**, selecione uma barra para consultar a série do tipo correspondente.
5. Para gerar o arquivo consolidado, escolha **Arquivo → Salvar como** e selecione **Arquivo do Power BI Desktop (*.pbix)** depois da atualização. Preserve a pasta do PBIP para continuar editando as definições separadamente.

O mapa usa Azure Maps e precisa de acesso ao serviço e da permissão aplicável na organização. As bolhas ficam em localidades de referência e representam totais da RISP. A base original não fornece coordenadas de ocorrências nem polígonos de RISP. A tabela e o gráfico da mesma página também exibem os totais regionais.

## Atualizar pelo MySQL existente

1. Confirme que o banco `seg_dashboard` do projeto está em execução e acessível pelo Windows. Para um MySQL local ou servidor existente, use seu endereço. Se o Compose já tiver o serviço `mysql-local`, inicie só essa ponte na raiz do projeto com `docker compose up -d --no-deps mysql-local`.
2. Para a versão do Compose sem essa ponte, o arquivo complementar incluído publica o encaminhamento apenas em `127.0.0.1:3306`. Execute no mesmo diretório e com o mesmo nome de projeto Compose usados para iniciar o banco existente.

   ```powershell
   docker compose -f compose.yaml -f powerbi/compose.mysql-local.yaml up -d --no-deps mysql-local
   ```

3. Instale o [Oracle MySQL Connector/NET](https://learn.microsoft.com/pt-br/power-query/connectors/mysql-database) compatível com o Power BI Desktop e reinicie o aplicativo.
4. Em **Página Inicial → Transformar dados → Editar parâmetros**, selecione `MySQL` em `FonteDados`. Confira `ServidorMySQL` (`127.0.0.1:3306` por padrão) e `BancoMySQL` (`seg_dashboard`). Aplique as alterações.
5. Quando solicitado, escolha autenticação de banco de dados e informe o usuário `analytics_reader` e a senha já configurada para ele. A senha fica nas credenciais do Desktop. Atualize e confira a última competência no filtro de mês. As quatro consultas usam somente leitura.

Para retornar à carga de referência de 2025, altere `FonteDados` para `Carga original 2025` e atualize novamente. Se a ponte complementar foi usada, pare somente a ponte com `docker compose -f compose.yaml -f powerbi/compose.mysql-local.yaml stop mysql-local`.

## Como interpretar os números

- O modelo tem três dimensões (`Periodo`, `RISP`, `Indicador`) e a tabela `Contagens`. Os três relacionamentos ativos filtram em uma direção, da dimensão para a tabela de contagens.
- O grão é **mês × RISP × indicador**. Os boletins vêm de `SEG_REGISTRO_MENSAL` e os tipos de `SEG_OCORRENCIA_MENSAL`. A atribuição de RISP segue a AISP vinculada ao registro.
- Em **Visão Geral**, **Análise Geográfica** e **Análise Temporal**, selecione um indicador por vez. O cartão de boletins acompanha ano, mês e região, mesmo quando outro indicador está selecionado.
- A participação estadual divide o total da RISP pelo total de todas as RISP para o mesmo indicador e período. A comparação mensal fica vazia quando falta o mês anterior. A variação percentual também fica vazia quando o denominador é zero.
- Tipos de ocorrência podem se sobrepor. A tabela de exploração apresenta cada indicador separadamente e evita um total que some indicadores diferentes.

## Azure Maps e autenticação

- Use uma versão atualizada do Power BI Desktop e entre com a conta do Power BI da organização, vinculada ao Microsoft Entra ID. O visual nativo usa o serviço gerenciado pelo Power BI e o projeto dispensa chave de API do Azure Maps. As credenciais do MySQL são configuradas separadamente.
- O administrador precisa habilitar o Azure Maps nas configurações do locatário. Consulte a região em **Ajuda → Sobre o Power BI**. A documentação de residência de dados indica roteamento para o endpoint brasileiro em locatários do Brasil. Para regiões ou nuvens sem suporte, o administrador deve avaliar a opção de processamento fora da região conforme a política da organização.
- A rede precisa permitir HTTPS para os endpoints aplicáveis do Azure Maps. Confira `atlas.microsoft.com` e o endpoint regional, como `br.atlas.microsoft.com` para o Brasil. Os nomes das localidades em `RISP[ponto_mapa]` podem ser enviados ao serviço para geocodificação.
- O mapa foi testado no Power BI Desktop. A habilitação e o acesso no Power BI Service dependem do locatário de destino.

[Introdução ao Azure Maps](https://learn.microsoft.com/pt-br/azure/azure-maps/power-bi-visual-get-started) · [Configurações do locatário](https://learn.microsoft.com/pt-br/azure/azure-maps/power-bi-visual-manage-access) · [Residência de dados](https://learn.microsoft.com/pt-br/azure/azure-maps/power-bi-visual-data-residency)

## Validação realizada

- O Desktop abriu o PBIP e carregou a base original. Em **Análise Geográfica**, selecionar uma barra filtrou o mapa e a tabela. Selecionar a bolha de Petrópolis filtrou ambos para Região Serrana, com 51.903 boletins e 5,4% do total estadual. Em **Tipos de Ocorrência**, selecionar **Total de furtos** exibiu sua série mensal.
- Foram conferidos a sintaxe dos arquivos JSON, os caminhos do PBIP e do PBIR, a ordem das cinco páginas, os campos consultados pelos 56 visuais e as seis regras explícitas de interação. As definições internas do relatório e os dois temas passaram pelos esquemas distribuídos com o Desktop.
- O serializador Tabular carregou `model.bim` com quatro tabelas, 13 medidas e três relacionamentos. O modelo está em BIM e o projeto não contém arquivos TMDL. A conferência anterior de totais e integridade da base original está em `validacao-dados.json`.
