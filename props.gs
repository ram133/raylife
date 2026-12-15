function demoScriptProperties() {
  const props = PropertiesService.getScriptProperties();

  props.setProperty('LAST_RUN_STATUS', 'ok');
  props.setProperties({
    MAX_RESULTS: '50',
    TARGET_PRIVACY: 'public'
  });

  const status = props.getProperty('LAST_RUN_STATUS');
  const all = props.getProperties();
  Logger.log(status);
  Logger.log(JSON.stringify(all));

  props.deleteProperty('LAST_RUN_STATUS');
}
