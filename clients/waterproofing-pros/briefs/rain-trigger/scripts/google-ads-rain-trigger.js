/**
 * Google Ads rain trigger for The Waterproofing Pros.
 *
 * Account: 117-323-8911
 * Campaign name must match exactly: Rain | PMax
 *
 * When any monitored town has a chance of rain above 40% in the next 24 hours:
 *   - pauses every other campaign this script can see
 *   - sets Rain | PMax daily budget to the sum of those daily budgets
 *     (shared budgets counted once)
 *   - replaces Rain | PMax locations with a 5-mile proximity on each wet town
 * When the forecast drops back under the threshold:
 *   - pauses Rain | PMax and sets its budget to $1
 *   - re-enables only campaigns labeled wp-rain-paused
 *
 * APPLY is false until you preview this script and flip it. Preview never
 * spends. Local Services campaigns are not returned by Google Ads Scripts
 * and will keep spending.
 *
 * Before the first live run, the rain campaign needs:
 *   - status paused
 *   - its own budget, not shared with another campaign
 *   - location option Presence (people in or regularly in your locations)
 *
 * Paste into Google Ads > Tools > Bulk actions > Scripts. Schedule hourly.
 */
var CONFIG = {
  RAIN_CAMPAIGN_NAME: 'Rain | PMax',
  APPLY: false,
  POP_THRESHOLD_PCT: 40,
  FORECAST_HOURS: 24,
  TOWN_RADIUS_MILES: 5,
  STANDBY_DAILY_BUDGET: 1,
  PAUSED_LABEL: 'wp-rain-paused',
  ACTIVE_LABEL: 'wp-rain-active',
  BUDGET_LABEL_PREFIX: 'wp-rain-budget-',
  USER_AGENT: 'waterproofing-pros-rain-trigger (mitchell@adaptingsocial.com)'
};

var TOWNS = [{"name":"Wall township","state":"NJ","lat":40.16583,"lon":-74.09799,"miles_from_hq":2.03},{"name":"Farmingdale borough","state":"NJ","lat":40.19836,"lon":-74.17008,"miles_from_hq":2.8},{"name":"Neptune township","state":"NJ","lat":40.21382,"lon":-74.05371,"miles_from_hq":3.74},{"name":"Neptune City borough","state":"NJ","lat":40.20048,"lon":-74.03334,"miles_from_hq":4.51},{"name":"Howell township","state":"NJ","lat":40.17811,"lon":-74.20623,"miles_from_hq":4.75},{"name":"Spring Lake Heights borough","state":"NJ","lat":40.14948,"lon":-74.04617,"miles_from_hq":4.75},{"name":"Belmar borough","state":"NJ","lat":40.17966,"lon":-74.02444,"miles_from_hq":5.0},{"name":"Lake Como borough","state":"NJ","lat":40.17001,"lon":-74.02486,"miles_from_hq":5.12},{"name":"Tinton Falls borough","state":"NJ","lat":40.26626,"lon":-74.09613,"miles_from_hq":5.32},{"name":"Avon-by-the-Sea borough","state":"NJ","lat":40.19142,"lon":-74.01511,"miles_from_hq":5.43},{"name":"Spring Lake borough","state":"NJ","lat":40.15376,"lon":-74.02685,"miles_from_hq":5.45},{"name":"Bradley Beach borough","state":"NJ","lat":40.2016,"lon":-74.01206,"miles_from_hq":5.63},{"name":"Asbury Park city","state":"NJ","lat":40.22288,"lon":-74.01023,"miles_from_hq":6.09},{"name":"Sea Girt borough","state":"NJ","lat":40.1305,"lon":-74.03384,"miles_from_hq":6.1},{"name":"Interlaken borough","state":"NJ","lat":40.23431,"lon":-74.01594,"miles_from_hq":6.16},{"name":"Ocean township","state":"NJ","lat":40.25441,"lon":-74.03194,"miles_from_hq":6.3},{"name":"Brielle borough","state":"NJ","lat":40.10534,"lon":-74.06441,"miles_from_hq":6.56},{"name":"Allenhurst borough","state":"NJ","lat":40.23595,"lon":-74.00242,"miles_from_hq":6.84},{"name":"Loch Arbour village","state":"NJ","lat":40.2323,"lon":-74.00001,"miles_from_hq":6.84},{"name":"Manasquan borough","state":"NJ","lat":40.11242,"lon":-74.03816,"miles_from_hq":6.87},{"name":"Deal borough","state":"NJ","lat":40.2497,"lon":-73.99746,"miles_from_hq":7.54},{"name":"Colts Neck township","state":"NJ","lat":40.29344,"lon":-74.16826,"miles_from_hq":7.56},{"name":"Eatontown borough","state":"NJ","lat":40.29162,"lon":-74.05412,"miles_from_hq":7.72},{"name":"Point Pleasant Beach borough","state":"NJ","lat":40.09257,"lon":-74.04517,"miles_from_hq":7.81},{"name":"Point Pleasant borough","state":"NJ","lat":40.07775,"lon":-74.06992,"miles_from_hq":8.23},{"name":"West Long Branch borough","state":"NJ","lat":40.2879,"lon":-74.02002,"miles_from_hq":8.45},{"name":"Shrewsbury township","state":"NJ","lat":40.31323,"lon":-74.07154,"miles_from_hq":8.79},{"name":"Brick township","state":"NJ","lat":40.06177,"lon":-74.10956,"miles_from_hq":8.94},{"name":"Lakewood township","state":"NJ","lat":40.07707,"lon":-74.19851,"miles_from_hq":8.95},{"name":"Bay Head borough","state":"NJ","lat":40.07032,"lon":-74.04816,"miles_from_hq":9.12},{"name":"Freehold borough","state":"NJ","lat":40.26022,"lon":-74.27588,"miles_from_hq":9.61},{"name":"Freehold township","state":"NJ","lat":40.22438,"lon":-74.29905,"miles_from_hq":9.83},{"name":"Long Branch city","state":"NJ","lat":40.29537,"lon":-73.9899,"miles_from_hq":9.88},{"name":"Shrewsbury borough","state":"NJ","lat":40.32645,"lon":-74.05737,"miles_from_hq":9.89},{"name":"Mantoloking borough","state":"NJ","lat":40.05669,"lon":-74.04816,"miles_from_hq":9.99},{"name":"Oceanport borough","state":"NJ","lat":40.31601,"lon":-74.02048,"miles_from_hq":10.05},{"name":"Little Silver borough","state":"NJ","lat":40.33695,"lon":-74.03454,"miles_from_hq":11.0},{"name":"Red Bank borough","state":"NJ","lat":40.34872,"lon":-74.06653,"miles_from_hq":11.23},{"name":"Monmouth Beach borough","state":"NJ","lat":40.3359,"lon":-73.98561,"miles_from_hq":12.2},{"name":"Fair Haven borough","state":"NJ","lat":40.36194,"lon":-74.03878,"miles_from_hq":12.52},{"name":"Marlboro township","state":"NJ","lat":40.34293,"lon":-74.2572,"miles_from_hq":12.81},{"name":"Holmdel township","state":"NJ","lat":40.37496,"lon":-74.17385,"miles_from_hq":13.05},{"name":"Rumson borough","state":"NJ","lat":40.36207,"lon":-74.00451,"miles_from_hq":13.24},{"name":"Manalapan township","state":"NJ","lat":40.28235,"lon":-74.34656,"miles_from_hq":13.61},{"name":"Toms River township","state":"NJ","lat":39.99426,"lon":-74.16615,"miles_from_hq":13.83},{"name":"Sea Bright borough","state":"NJ","lat":40.35943,"lon":-73.97489,"miles_from_hq":13.86},{"name":"Jackson township","state":"NJ","lat":40.09093,"lon":-74.36127,"miles_from_hq":14.6},{"name":"Englishtown borough","state":"NJ","lat":40.29614,"lon":-74.35958,"miles_from_hq":14.67},{"name":"Middletown township","state":"NJ","lat":40.40479,"lon":-74.0714,"miles_from_hq":14.97},{"name":"Lavallette borough","state":"NJ","lat":39.96947,"lon":-74.07188,"miles_from_hq":15.5},{"name":"Atlantic Highlands borough","state":"NJ","lat":40.41177,"lon":-74.01984,"miles_from_hq":16.1},{"name":"Highlands borough","state":"NJ","lat":40.40423,"lon":-73.98819,"miles_from_hq":16.24},{"name":"Lakehurst borough","state":"NJ","lat":40.01312,"lon":-74.32036,"miles_from_hq":16.3},{"name":"Hazlet township","state":"NJ","lat":40.42563,"lon":-74.16869,"miles_from_hq":16.43},{"name":"Matawan borough","state":"NJ","lat":40.41104,"lon":-74.23653,"miles_from_hq":16.44},{"name":"Millstone township","state":"NJ","lat":40.21334,"lon":-74.43168,"miles_from_hq":16.63},{"name":"Seaside Heights borough","state":"NJ","lat":39.94491,"lon":-74.07829,"miles_from_hq":17.13},{"name":"Keyport borough","state":"NJ","lat":40.43263,"lon":-74.20034,"miles_from_hq":17.25},{"name":"Island Heights borough","state":"NJ","lat":39.9418,"lon":-74.14384,"miles_from_hq":17.27},{"name":"Aberdeen township","state":"NJ","lat":40.43007,"lon":-74.22508,"miles_from_hq":17.45},{"name":"Pine Beach borough","state":"NJ","lat":39.93606,"lon":-74.16979,"miles_from_hq":17.83},{"name":"Old Bridge township","state":"NJ","lat":40.40463,"lon":-74.30854,"miles_from_hq":17.85},{"name":"Union Beach borough","state":"NJ","lat":40.44749,"lon":-74.17005,"miles_from_hq":17.93},{"name":"South Toms River borough","state":"NJ","lat":39.93905,"lon":-74.20701,"miles_from_hq":18.04},{"name":"Keansburg borough","state":"NJ","lat":40.45187,"lon":-74.15563,"miles_from_hq":18.13},{"name":"Ocean Gate borough","state":"NJ","lat":39.92645,"lon":-74.13476,"miles_from_hq":18.3},{"name":"Seaside Park borough","state":"NJ","lat":39.92637,"lon":-74.07871,"miles_from_hq":18.4},{"name":"Monroe township","state":"NJ","lat":40.31948,"lon":-74.42879,"miles_from_hq":18.64},{"name":"Beachwood borough","state":"NJ","lat":39.9284,"lon":-74.20219,"miles_from_hq":18.69},{"name":"Roosevelt borough","state":"NJ","lat":40.22074,"lon":-74.47016,"miles_from_hq":18.7},{"name":"Berkeley township","state":"NJ","lat":39.91291,"lon":-74.19309,"miles_from_hq":19.62},{"name":"Spotswood borough","state":"NJ","lat":40.39361,"lon":-74.39274,"miles_from_hq":20.14},{"name":"Jamesburg borough","state":"NJ","lat":40.34904,"lon":-74.4402,"miles_from_hq":20.2},{"name":"Helmetta borough","state":"NJ","lat":40.37842,"lon":-74.42338,"miles_from_hq":20.66},{"name":"Manchester township","state":"NJ","lat":39.96162,"lon":-74.37532,"miles_from_hq":20.89},{"name":"Sayreville borough","state":"NJ","lat":40.46695,"lon":-74.32019,"miles_from_hq":21.84},{"name":"Plumsted township","state":"NJ","lat":40.04572,"lon":-74.48525,"miles_from_hq":21.85},{"name":"Upper Freehold township","state":"NJ","lat":40.15357,"lon":-74.52931,"miles_from_hq":21.87},{"name":"South Amboy city","state":"NJ","lat":40.48639,"lon":-74.27876,"miles_from_hq":22.1},{"name":"Hightstown borough","state":"NJ","lat":40.26846,"lon":-74.5258,"miles_from_hq":22.17},{"name":"South River borough","state":"NJ","lat":40.44565,"lon":-74.37846,"miles_from_hq":22.31},{"name":"East Windsor township","state":"NJ","lat":40.25914,"lon":-74.53358,"miles_from_hq":22.43},{"name":"East Brunswick township","state":"NJ","lat":40.42625,"lon":-74.41824,"miles_from_hq":22.68},{"name":"Cranbury township","state":"NJ","lat":40.31345,"lon":-74.52023,"miles_from_hq":22.84},{"name":"Perth Amboy city","state":"NJ","lat":40.52016,"lon":-74.27133,"miles_from_hq":24.13},{"name":"Milltown borough","state":"NJ","lat":40.45022,"lon":-74.43479,"miles_from_hq":24.48},{"name":"Lacey township","state":"NJ","lat":39.85515,"lon":-74.26715,"miles_from_hq":24.51},{"name":"Edison township","state":"NJ","lat":40.5044,"lon":-74.34884,"miles_from_hq":24.83},{"name":"Allentown borough","state":"NJ","lat":40.17858,"lon":-74.59006,"miles_from_hq":24.94},{"name":"South Brunswick township","state":"NJ","lat":40.3847,"lon":-74.52276,"miles_from_hq":25.19},{"name":"Robbinsville township","state":"NJ","lat":40.22382,"lon":-74.59499,"miles_from_hq":25.28},{"name":"Staten Island borough","state":"NY","lat":40.56126,"lon":-74.1399,"miles_from_hq":25.61},{"name":"North Hanover township","state":"NJ","lat":40.08996,"lon":-74.58544,"miles_from_hq":25.66},{"name":"North Brunswick township","state":"NJ","lat":40.45039,"lon":-74.47942,"miles_from_hq":26.15},{"name":"Plainsboro township","state":"NJ","lat":40.33781,"lon":-74.58073,"miles_from_hq":26.42},{"name":"New Brunswick city","state":"NJ","lat":40.48668,"lon":-74.44441,"miles_from_hq":26.7},{"name":"Highland Park borough","state":"NJ","lat":40.50079,"lon":-74.42791,"miles_from_hq":26.92},{"name":"New Hanover township","state":"NJ","lat":40.01397,"lon":-74.57502,"miles_from_hq":27.08},{"name":"Woodbridge township","state":"NJ","lat":40.56126,"lon":-74.29238,"miles_from_hq":27.18},{"name":"Metuchen borough","state":"NJ","lat":40.54245,"lon":-74.36277,"miles_from_hq":27.49},{"name":"Carteret borough","state":"NJ","lat":40.58379,"lon":-74.22746,"miles_from_hq":27.74},{"name":"West Windsor township","state":"NJ","lat":40.29025,"lon":-74.62767,"miles_from_hq":27.75},{"name":"Chesterfield township","state":"NJ","lat":40.11918,"lon":-74.66289,"miles_from_hq":29.2},{"name":"Hamilton township","state":"NJ","lat":40.20627,"lon":-74.67527,"miles_from_hq":29.43},{"name":"Wrightstown borough","state":"NJ","lat":40.02559,"lon":-74.63191,"miles_from_hq":29.47},{"name":"Rahway city","state":"NJ","lat":40.60715,"lon":-74.28053,"miles_from_hq":30.0}];

function main() {
  var wet;
  try {
    wet = wetTowns();
  } catch (error) {
    Logger.log('Weather check failed. No campaign changes. ' + error);
    return;
  }
  var rain = findRainCampaign();
  if (!rain) {
    Logger.log('No change. Need exactly one campaign named "' + CONFIG.RAIN_CAMPAIGN_NAME + '".');
    return;
  }
  var holding = campaignsWithLabel(CONFIG.PAUSED_LABEL);
  var rainOn = rain.isEnabled();
  Logger.log('Wet towns: ' + wet.length + ' of ' + TOWNS.length + '. Rain enabled: ' + rainOn + '. Holding: ' + holding.length + '. APPLY: ' + CONFIG.APPLY);

  if (wet.length > 0) {
    if (!rainOn && !prepareRain(rain, holding)) return;
    replaceProximities(rain, wet);
    if (!rainOn) enableRain(rain);
    return;
  }
  if (rainOn || holding.length > 0) {
    stopRain(rain, holding);
  } else {
    Logger.log('Forecast is under the threshold and rain mode is off. No changes.');
  }
}

function prepareRain(rain, holding) {
  var amount = readRememberedBudget(rain);
  if (holding.length === 0) {
    var plan = budgetPlan(rain);
    if (plan.error) {
      Logger.log(plan.error);
      return false;
    }
    amount = plan.amount;
    rememberBudget(rain, amount);
    for (var i = 0; i < plan.campaigns.length; i++) {
      mutate(plan.campaigns[i], 'label+pause ' + plan.campaigns[i].getName(), function (campaign) {
        ensureLabel(CONFIG.PAUSED_LABEL);
        campaign.applyLabel(CONFIG.PAUSED_LABEL);
        campaign.pause();
      });
    }
  }
  if (!(amount > 0)) {
    Logger.log('No rain budget amount yet. Refusing to enable.');
    return false;
  }
  mutate(rain, 'set rain budget ' + amount, function (campaign) {
    campaign.getBudget().setAmount(amount);
  });
  return true;
}

function enableRain(rain) {
  mutate(rain, 'enable ' + CONFIG.RAIN_CAMPAIGN_NAME, function (campaign) {
    ensureLabel(CONFIG.ACTIVE_LABEL);
    campaign.applyLabel(CONFIG.ACTIVE_LABEL);
    campaign.enable();
  });
}

function stopRain(rain, holding) {
  mutate(rain, 'pause rain and set standby budget', function (campaign) {
    campaign.pause();
    campaign.getBudget().setAmount(CONFIG.STANDBY_DAILY_BUDGET);
    removeLabelIfPresent(campaign, CONFIG.ACTIVE_LABEL);
    removeBudgetLabels(campaign);
  });
  for (var i = 0; i < holding.length; i++) {
    mutate(holding[i], 'enable ' + holding[i].getName(), function (campaign) {
      campaign.enable();
      campaign.removeLabel(CONFIG.PAUSED_LABEL);
    });
  }
}

function budgetPlan(rain) {
  var rainBudgetId = String(rain.getBudget().getId());
  var seen = {};
  var amount = 0;
  var victims = [];
  var all = allCampaigns();
  for (var i = 0; i < all.length; i++) {
    var campaign = all[i];
    if (!campaign.isEnabled()) continue;
    var budget = campaign.getBudget();
    var budgetId = String(budget.getId());
    if (String(campaign.getId()) !== String(rain.getId()) && budgetId === rainBudgetId) {
      return {error: 'Rain campaign shares a budget with ' + campaign.getName() + '. No changes.'};
    }
    if (String(campaign.getId()) === String(rain.getId())) continue;
    victims.push(campaign);
    if (!seen[budgetId]) {
      seen[budgetId] = true;
      amount += Number(budget.getAmount());
    }
  }
  amount = Math.round(amount * 100) / 100;
  if (!(amount > 0)) {
    return {error: 'Enabled daily budget sum is $0. No changes.'};
  }
  Logger.log('Rain budget will be ' + amount + ' from ' + victims.length + ' campaign(s).');
  return {amount: amount, campaigns: victims};
}

function replaceProximities(campaign, wet) {
  if (!CONFIG.APPLY) {
    Logger.log('PLAN  replace locations with ' + wet.length + ' proximities of ' + CONFIG.TOWN_RADIUS_MILES + ' miles');
    return;
  }
  var locations = campaign.targeting().targetedLocations().get();
  while (locations.hasNext()) locations.next().remove();
  var proximities = campaign.targeting().targetedProximities().get();
  while (proximities.hasNext()) proximities.next().remove();
  for (var i = 0; i < wet.length; i++) {
    campaign.addProximity(
      wet[i].lat,
      wet[i].lon,
      CONFIG.TOWN_RADIUS_MILES,
      'MILES'
    );
  }
  Logger.log('APPLY replace locations with ' + wet.length + ' proximities');
}

function wetTowns() {
  var groups = {};
  for (var i = 0; i < TOWNS.length; i++) {
    var town = TOWNS[i];
    var key = (Math.round(town.lat * 5) / 5) + ',' + (Math.round(town.lon * 5) / 5);
    if (!groups[key]) groups[key] = [];
    groups[key].push(town);
  }
  var wet = [];
  for (var groupKey in groups) {
    if (!groups.hasOwnProperty(groupKey)) continue;
    var members = groups[groupKey];
    var lat = 0;
    var lon = 0;
    for (var j = 0; j < members.length; j++) {
      lat += members[j].lat;
      lon += members[j].lon;
    }
    lat = lat / members.length;
    lon = lon / members.length;
    if (pointIsWet(lat, lon)) {
      for (var k = 0; k < members.length; k++) wet.push(members[k]);
    }
  }
  return wet;
}

function pointIsWet(lat, lon) {
  var points = fetchJson('https://api.weather.gov/points/' + lat.toFixed(4) + ',' + lon.toFixed(4));
  var grid = fetchJson(points.properties.forecastGridData);
  var values = grid.properties.probabilityOfPrecipitation.values || [];
  var now = new Date().getTime();
  var end = now + CONFIG.FORECAST_HOURS * 60 * 60 * 1000;
  for (var i = 0; i < values.length; i++) {
    if (values[i].value === null || values[i].value <= CONFIG.POP_THRESHOLD_PCT) continue;
    var window = parseValidTime(values[i].validTime);
    if (window.start < end && window.end > now) return true;
  }
  return false;
}

function parseValidTime(validTime) {
  var parts = String(validTime).split('/');
  var start = new Date(parts[0]).getTime();
  var hours = 0;
  var match = String(parts[1] || '').match(/(\d+)H/);
  var dayMatch = String(parts[1] || '').match(/(\d+)D/);
  var minuteMatch = String(parts[1] || '').match(/(\d+)M/);
  if (dayMatch) hours += Number(dayMatch[1]) * 24;
  if (match) hours += Number(match[1]);
  if (minuteMatch) hours += Number(minuteMatch[1]) / 60;
  return {start: start, end: start + hours * 60 * 60 * 1000};
}

function fetchJson(url) {
  var response = UrlFetchApp.fetch(url, {
    muteHttpExceptions: true,
    headers: {
      'User-Agent': CONFIG.USER_AGENT,
      'Accept': 'application/geo+json'
    }
  });
  var code = response.getResponseCode();
  if (code !== 200) {
    throw new Error('Weather HTTP ' + code + ' for ' + url);
  }
  return JSON.parse(response.getContentText());
}

function findRainCampaign() {
  var matches = [];
  var all = allCampaigns();
  for (var i = 0; i < all.length; i++) {
    if (all[i].getName() === CONFIG.RAIN_CAMPAIGN_NAME) matches.push(all[i]);
  }
  if (matches.length !== 1) return null;
  return matches[0];
}

function allCampaigns() {
  var found = [];
  pushSelector(found, function () { return AdsApp.campaigns(); });
  pushSelector(found, function () { return AdsApp.performanceMaxCampaigns(); });
  if (AdsApp.videoCampaigns) {
    pushSelector(found, function () { return AdsApp.videoCampaigns(); });
  }
  return found;
}

function pushSelector(found, selectorFn) {
  try {
    var iterator = selectorFn().get();
    while (iterator.hasNext()) {
      var campaign = iterator.next();
      if (campaign.isDeleted && campaign.isDeleted()) continue;
      found.push(campaign);
    }
  } catch (error) {
    Logger.log('Selector skipped: ' + error);
  }
}

function campaignsWithLabel(labelName) {
  var found = [];
  var all = allCampaigns();
  for (var i = 0; i < all.length; i++) {
    if (campaignHasLabel(all[i], labelName)) found.push(all[i]);
  }
  return found;
}

function campaignHasLabel(campaign, labelName) {
  var labels = campaign.labels().withCondition("Name = '" + labelName.replace(/'/g, "\\'") + "'").get();
  return labels.hasNext();
}

function rememberBudget(campaign, amount) {
  var cents = String(Math.round(amount * 100));
  if (!CONFIG.APPLY) {
    Logger.log('PLAN  remember budget $' + amount);
    return;
  }
  removeBudgetLabels(campaign);
  var name = CONFIG.BUDGET_LABEL_PREFIX + cents;
  ensureLabel(name);
  campaign.applyLabel(name);
}

function readRememberedBudget(campaign) {
  var labels = campaign.labels().get();
  while (labels.hasNext()) {
    var name = labels.next().getName();
    if (name.indexOf(CONFIG.BUDGET_LABEL_PREFIX) === 0) {
      return Number(name.substring(CONFIG.BUDGET_LABEL_PREFIX.length)) / 100;
    }
  }
  return 0;
}

function removeBudgetLabels(campaign) {
  var labels = campaign.labels().get();
  var names = [];
  while (labels.hasNext()) {
    var name = labels.next().getName();
    if (name.indexOf(CONFIG.BUDGET_LABEL_PREFIX) === 0) names.push(name);
  }
  for (var i = 0; i < names.length; i++) campaign.removeLabel(names[i]);
}

function removeLabelIfPresent(campaign, labelName) {
  if (campaignHasLabel(campaign, labelName)) campaign.removeLabel(labelName);
}

function ensureLabel(name) {
  var existing = AdsApp.labels().withCondition("Name = '" + name.replace(/'/g, "\\'") + "'").get();
  if (!existing.hasNext()) {
    AdsApp.createLabel(name);
  }
}

function mutate(campaign, description, fn) {
  Logger.log((CONFIG.APPLY ? 'APPLY ' : 'PLAN  ') + description);
  if (CONFIG.APPLY) fn(campaign);
}
