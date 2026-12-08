# Power BI Desktop

Use a conexão MySQL do Power BI Desktop com um usuário separado que possua somente SELECT no banco `seg_dashboard`. O guia original está em `docs/original/GUIA_DE_ACESSO.pdf`; não reutilize as instruções de senha vazia ou conexão insegura em produção.

A medida de boletins deve usar exclusivamente a tabela de registros mensais; cada indicador deve ser filtrado pelo respectivo tipo. Configure os relacionamentos conforme as chaves estrangeiras do SQL. Evite somar tipos sobrepostos e não use a ponte município/CISP para atribuir todo o total a cada município.

```dax
Total BOs = SUM(SEG_REGISTRO_MENSAL[REME_QT_REGISTRO_OCORRENCIAS])
Quantidade Indicador = SUM(SEG_OCORRENCIA_MENSAL[OCME_QT_OCORRENCIA])
```

## Abrir uma cópia autorizada

- **PBIP.** Solicite ao responsável pelo projeto A3 o `model.bim` correspondente a esta revisão e o respectivo SHA-256 por canal privado. Confira o checksum e coloque o arquivo em `powerbi/RJ Crime Analytics.SemanticModel/model.bim`. Abra `RJ Crime Analytics.pbip` no Power BI Desktop. O relatório referencia esse modelo por caminho relativo. Preserve o nome das pastas.
- **PBIX.** Solicite a exportação autorizada se precisar do arquivo independente. O PBIX local contém um `DataModel` e dados de segurança internos e fica fora do Git. Abra a cópia recebida no Desktop para validar a origem dos dados e as cinco páginas.
- **Atualização opcional.** Use os passos do [guia PBIP](GUIA-PBIP.md) para conectar a uma instalação autorizada do MySQL via loopback. Use uma conta com acesso de leitura e mantenha o cache e as configurações locais fora do Git.
