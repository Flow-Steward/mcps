# Maestro B2B Ad Library

Install this catalog entry to search the [ad library](https://maestrogtm.com/b2b-ad-library/) without an account or API key. The connection uses Streamable HTTP.

## Check the connection

Ask your assistant to find the two newest HubSpot ads in the library and return each ad’s source link. The underlying call is `search_ads` with these arguments.

```json
{"advertiser":"HubSpot","sort":"newest","limit":2}
```

Check the advertiser and open each result’s library URL to inspect the original record. The library reports which ads it observed. It cannot tell you what they cost or how well they performed.

The [setup guide](https://maestrogtm.com/b2b-ad-library/connect/) covers visual search limits and personal keys. Saving ads to boards and tracking brands require a personal key. This entry provides public research access.
