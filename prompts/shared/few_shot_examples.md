# Few-Shot Examples for Smart Data Model Classification

## Example 1: Parking Domain

**Input Entity:**
```json
{
  "id": "urn:ngsi-ld:ParkingSpot:santander:daoiz_velarde_1_5:3",
  "type": "ParkingSpot",
  "category": ["onStreet"],
  "location": {
    "coordinates": [-3.80356167695194, 43.46296641666926],
    "type": "Point"
  },
  "name": "A-13",
  "refParkingSite": "urn:ngsi-ld:ParkingSite:santander:daoiz_velarde_1_5",
  "status": "free",
  "@context": [
    "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
    "https://raw.githubusercontent.com/smart-data-models/dataModel.Parking/master/context.jsonld"
  ]
}
```

**Expected Output:**
```json
{
  "subject": "Parking",
  "datamodelname": "ParkingSpot",
  "explanation": "This entity models an individual parking place and matches the ParkingSpot data model: it specifies role (category: onStreet), identifier (name: A-13), parent facility relation (refParkingSite), and availability (status: free), enabling management tasks like availability monitoring, routing, grouping by site, and applying spot-specific policies or pricing."
}
```

---

## Example 2: Energy Domain

**Input Entity:**
```json
{
  "id": "urn:ngsi-ld:SolarEnergy:id:BHDU:88967916",
  "type": "SolarEnergy",
  "activePower": {
    "L1": 17.3,
    "L2": 19.5,
    "L3": 20.4
  },
  "address": {
    "addressCountry": "India",
    "addressLocality": "New Delhi",
    "addressRegion": "Delhi",
    "postOfficeBoxNumber": "",
    "postalCode": "110001",
    "streetAddress": "Jai Singh Marg, Hanuman Road Area, Connaught Place"
  },
  "alternateName": "Solar energy source 1",
  "areaServed": "",
  "current": {
    "L1": 1.2,
    "L2": 1.2,
    "L3": 1.3,
    "N": 0.7
  },
  "dataDescriptor": "urn:ngsi-ld:SolarEnergy:dataDescriptor:TTTK:11491249",
  "dataProvider": "",
  "dateCreated": "2022-01-10T01:49:09Z",
  "dateModified": "2022-01-10T01:50:52Z",
  "description": "Solar energy source 1",
  "energyGenerated": 766.1,
  "frequency": 50,
  "location": {
    "coordinates": [-35.589575, -78.339812],
    "type": "Point"
  },
  "maxSolarPowerMeasure": 989.8,
  "name": "Solar Energy measured at resource 1",
  "observationDateTime": "2022-01-20T20:02:52Z",
  "owner": [
    "urn:ngsi-ld:SolarEnergy:items:DACI:25767721",
    "urn:ngsi-ld:SolarEnergy:items:YVQJ:55840840"
  ],
  "phaseCurrent": {
    "L1": 111.5,
    "L2": 109.3,
    "L3": 111.0
  },
  "phaseVoltage": {
    "L1": 120.5,
    "L2": 116.4,
    "L3": 119.8
  },
  "powerFactor": {
    "L1": 0.7,
    "L2": 0.7,
    "L3": 0.5
  },
  "reactivePower": {
    "L1": 108.1,
    "L2": 107.0,
    "L3": 106.5
  },
  "seeAlso": ["urn:ngsi-ld:SolarEnergy:items:XREG:08856151"],
  "source": "",
  "totalActivePower": 873.9,
  "totalEnergyGenerated": 527.6,
  "totalReactivePower": 110.8,
  "voltage": 122.0,
  "@context": [
    "https://smart-data-models.github.io/dataModel.Energy/context.jsonld",
    "https://raw.githubusercontent.com/smart-data-models/dataModel.Energy/master/context.jsonld"
  ]
}
```

**Expected Output:**
```json
{
  "subject": "Energy",
  "datamodelname": "SolarEnergy",
  "explanation": "This entity matches the SolarEnergy data model: it provides generation metrics (energyGenerated, totalEnergyGenerated, totalActivePower), per‑phase electrical parameters (phaseVoltage, phaseCurrent, activePower, reactivePower, powerFactor), site identifiers (name, alternateName, address, owner), and capacity (maxSolarPowerMeasure) to support monitoring, performance assessment, billing, and operator linkage."
}
```

---

## Example 3: Transportation Domain

**Input Entity:**
```json
{
  "id": "urn:ngsi-ld:BikeLane:BikeLane-AveMed-Benidorm-123456",
  "type": "BikeLane",
  "address": {
    "streetAddress": "37 Avenida del Mediterráneo",
    "addressCountry": "ES",
    "addressLocality": "Benidorm"
  },
  "dataProvider": "LaneSensor-12345",
  "dateObserved": "2021-02-20T06:45:00Z",
  "description": "Información del carril bici",
  "laneLength": 150,
  "laneOccupancy": 7,
  "laneWidth": 2,
  "location": {
    "coordinates": [-8.768460000000001, 42.60214472222222],
    "type": "Point"
  },
  "name": "Carril bici - Avenida del Mediterráneo",
  "@context": [
    "https://raw.githubusercontent.com/smart-data-models/dataModel.Transportation/master/context.jsonld"
  ]
}
```

**Expected Output:**
```json
{
  "subject": "Transportation",
  "datamodelname": "BikeLane",
  "explanation": "This entity matches the BikeLane data model: it captures physical dimensions (laneWidth, laneLength), usage (laneOccupancy), descriptive metadata (name, description), and source attribution (dataProvider) to support mapping, capacity and demand assessment, routing, safety analysis, and integration into mobility and urban planning systems."
}
```

---

## Example 4: Ports Domain

**Input Entity:**
```json
{
  "id": "urn:ngsi-ld:BoatPlacePricing:BoatPlacePricing:MNCA-BPP-Range-FG",
  "type": "BoatPlacesPricing",
  "alternateName": "Riviera Port - Pricing of the Places by Categories",
  "areaServed": "Riviera Port",
  "dateLastReported": "2020-03-17T08:45:00Z",
  "description": "Pricing of the Places by Categories",
  "fairing": {
    "day": 17.3,
    "week": 87.0,
    "month": 260.9
  },
  "location": {
    "type": "Polygon",
    "coordinates": [[[100, 0], [101, 0], [101, 1], [100, 1], [100, 0]]]
  },
  "maxDraft": 2.55,
  "maxLength": 7.99,
  "maxWidth": 2.8,
  "minLength": 7,
  "name": "Riviera-Port-NCE-SPAP-BPA-Range-FG",
  "passage": {
    "day": 29.45,
    "week": 200.15,
    "month": 821.2
  },
  "period": "season",
  "refSeaPort": "urn:ngsi-ld:SeaPort:Riviera-Port-NCE-SP-001",
  "resident": {
    "month": 760.41,
    "annual": 9125.0
  },
  "seeAlso": "https://ccinicecotedazur/docs/tarifs-plaisance-yachting-ports-passage-2019",
  "spotCategoryRange": ["F", "G"],
  "validFrom": "2021-01-01T17:21:20Z",
  "validThrough": "2021-02-10T17:21:20Z",
  "wintering": {
    "day": 27.0,
    "week": 185.0,
    "month": 775.0
  },
  "@context": [
    "https://raw.githubusercontent.com/smart-data-models/dataModel.Ports/master/context.jsonld"
  ]
}
```

**Expected Output:**
```json
{
  "subject": "Ports",
  "datamodelname": "BoatPlacesPricing",
  "explanation": "This entity matches the BoatPlacePricing data model: it encodes tariffs for stay types (fairing, passage, resident, wintering) across billing periods, spot category ranges, berth suitability limits (maxLength, maxWidth, maxDraft, minLength), scope/applicability (areaServed, period, refSeaPort, validFrom/validThrough), and identifiers (name, alternateName, description) to support rate determination, vessel-place matching, and integration into booking, billing, and port management."
}
```

---

## Example 5: Waste Management Domain

**Input Entity:**
```json
{
  "id": "urn:ngsi-ld:wastecontainer:1021:AAWD",
  "type": "WasteContainer",
  "RFID": "67855734",
  "binCapacity": 43,
  "binColor": "Green",
  "binFullnessThreshold": 80,
  "binId": "12",
  "binLoggedTime": "2021-03-01T15:51:02+05:30",
  "binMaxLoad": 75,
  "binRecommendedLoad": 30,
  "license_plate": "KA23F2345",
  "location": {
    "coordinates": [-8.768460000000001, 42.60214472222222],
    "type": "Point"
  },
  "wardId": "21",
  "@context": [
    "https://raw.githubusercontent.com/smart-data-models/dataModel.WasteManagement/master/context.jsonld"
  ]
}
```

**Expected Output:**
```json
{
  "subject": "WasteManagement",
  "datamodelname": "WasteContainer",
  "explanation": "This entity matches the WasteContainer data model: it records identifiers and tracking (binId, RFID, binLoggedTime), capacity and load metrics (binCapacity, binMaxLoad, binRecommendedLoad, binFullnessThreshold), visual/type info (binColor), and operational context (wardId, license_plate) to enable collection planning, fill‑level monitoring, routing, asset inventory, and maintenance."
}
```
