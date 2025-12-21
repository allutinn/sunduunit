# Plan

## 1. Find the careers page

- Paste links for the crawler to navigate
- When in final page, make sure that no further can be passed:
  * Check that no further urls that could provide more value
  * Check that there exists a listing
  * Check that there does not exists "all jobs, browse more" etc
  * Check that there exists "no open applications etc"
  * Finally take a picture and make a final verdict based on that

### Available outcomes:

* **ERROR**: no careers page found
* **ERROR**: something went wrong with requests
* **ERROR**: token amount exceeded limits
* **SUCCESS**: final page found, listing exists based on links identified
* **SUCCESS**: final page found, listing exists BUT REQUIRES ADDITIONAL STEPS (show all, click browse, etc)
* **SUCCESS**: final page found, but no open application existing
* **SUCCESS**: final page found, PICTURE ANALYZED AND APPROVED

### Features:
- extract links
- filter links
- select from links
- navigate to site
- identify action on suspected site (text or image)
- notify following agents of possible actions required

### Input:
- homepage of the company

## 2. Select DOM-subsection for jobitems

- Get all links existing on site
- Find all the separate job-items from paths → return href list
- **A. Build selectors**
  - Extract DOM-metadata, return only containers that have all these links & filter top 3 based on selector length
  - Let LLM decide which selector to take
    * Should be one that persists: #id, class, attributes; if not available temporary dom selector passes also)
    * Check the selector for whole html to make sure it returns ONLY ONE item (but just call inside the subsection?)
- **B. Navigate through path logic 
  - If paths allows, the job-ids can be also selected based on link structure (regex & javascript)

### Features
- extract links
- filter links
- extract dom metadata
- decide best dom-element
- test selectors for dom (full page & make sure select only one)
- fall-back to 1. if fails

### Input:
- careers-page to company
- actions required to render all items

## 3. Create selectors that extract all job items

- **A. For every page, first select DOM subsection and then create selectors that return all job items**
  - Prerequisites: needs the DOM-selectors to work on every page, has to be passed from previous agent
- **B. For every page, use selectors to whole page**
  - Prerequisites: the dom selectors need to have been tested on previous phase to whole page, returning only one

### Features
- extract items from list
- validate results
- fall-back to 2. if fails


=> FORWARD HERE IF NAVIGATION IS REQUIRED FOR THE CAREERS LISTING

### Input:
- no input

## 4. Select potential elements for next page navigation
- Find pagination based on dom-element scoring
- Pass the top items for the LLM to choose from
- Pass the selectors given for navigating text page

### Features
- extract dom metadata for next page
- pass llm to select right one
- test that navigating works

### Input:
- no input

## 5. Next page to navigate?
- **A. Attempt to navigate next page by url**
  - If params allow (can be read from url after 4.), we can keep on navigating forward, and take jobitems in between
  - Stop signal: take all items from the page, if they are identical to previous payloads for next site => stop signal

### Features
- extracts data according 3. 
- compares data input to previous site (empty / same as previous => stop)
- decide whether to use params or dom-clickin to navigate (dom-clicking from 4.)
- decides when last page has been reached

### Input:
- takes the list extractor from 3.
- dom-navigation from 4.


# Deciding the architecture
- Where is the division between javascript and python logic
- We might want to save all agent generated code to database as runnable js strings
- If the LLM:s have also other column "next action", "scrape type" or "order", these can be utilized to run python javascript code dynamically. This would however leave a lot of computing JS-side and make it harder to control and prone to bugs
- Potentially identifying different types & variables required for doing browsing?
