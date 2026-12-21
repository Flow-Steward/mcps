# B2B Influencers

Install the catalog entry or use the [Streamable HTTP setup guide](https://b2binfluencer.marketing/for-agents/). The server is read-only and needs no API key.

## Check the connection

Ask your assistant to find two newsletters covering cybersecurity with at least one recorded sponsor. For each one, return its profile link and name a past sponsor.

The underlying call is `search_publications` with these arguments.

```json
{"kind":"newsletter","topic":"cybersecurity","has_sponsors":true,"limit":2}
```

Check that each result includes `cybersecurity` in `topics` and a nonempty `sponsors` list. Use `topic` for an exact tag. A keyword search can match incidental mentions.

Open the returned profiles to check the examples. A topic tag describes the content and does not establish who reads it. See the [research methodology](https://b2binfluencer.marketing/methodology/) and [attribution terms](https://b2binfluencer.marketing/terms/) before sharing results.
