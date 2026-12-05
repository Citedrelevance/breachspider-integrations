# BreachSpider
BreachSpider finds the CVEs that affect an industrial or IT device at its exact firmware version. Each finding gives its source and, where one is published, the vendor fix.

## Publisher: BreachSpider

## Prerequisites
A BreachSpider API key. A free 14-day trial key works with both operations.

## Supported Operations
### Check devices for vulnerabilities
Finds the CVEs that affect each device at its exact firmware version. Send the vendor, the product and the version as your inventory writes them.

### Find a CVE
Finds one CVE by its identifier, with its scores, known exploitation and vendor advisories.

## Obtaining Credentials
Get a key at [breachspider.com/developers](https://breachspider.com/developers). Paste the key as it is; the connector adds the rest.

## Getting Started
Add **Check devices for vulnerabilities** to a flow with these values: vendor `Moxa`, product `EDS-518A`, version `V3.5`.

## Known Issues and Limitations
- A result with no CVEs does not mean the device is secure. Read **Assessment** and **Needs review** before acting on a result.
- A match status other than `resolved` means the device was not identified, so it was not checked.
- A trial key can check up to 25 devices in one request.
- Never send host names, IP or MAC addresses or serial numbers. Use a neutral label such as `PLC-01`.

## Deployment Instructions
Install the [Power Platform Connectors CLI](https://learn.microsoft.com/en-us/connectors/custom-connectors/paconn-cli) and run:

```
paconn login
paconn create --api-def apiDefinition.swagger.json --api-prop apiProperties.json --icon icon.png
```
