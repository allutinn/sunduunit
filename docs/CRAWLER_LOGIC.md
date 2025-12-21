# Logic how the crawling is executed
- Every crawl is being seperated into an abstracted function
- Each langgraph node calls (indirectly) this function in each crawl step

- process_next_step(preprocess_js: str, llm_prompt: str, validate: list[any])
    - Each step is optional
    - preprocess_js:
        - Uses javascript logic to get dom-metadata, scoring, etc., that is suitable for getting a list of potential choices. Should include all required data for the llm to select the next action
    - llm_prompt:
        - preprocessed datastructure is being passed to the llm, which according to prompt does the decision for the next action
        - this can be selecting the right link, right selector, building a specific selector (prefer selection of selector if suitable)
    - execute_step:
    - validate:
        - predefined validation for making sure that the returned output is suitable
        - can be checking the value contents, lenght, testings selectors for dom-subsection & full html for identical match 
        - can also be a llm call to evaluate the proper output value
        - if validate does not pass, we call the validator agent for doing further preprocessing

- validator_agent
    - takes the validation output with input and output
    - tries to troubleshoot the issue (not found, unsufficient data, more specific selector etc.)

- get_careers_page
    - process_next_step
        - preprocess_js: get all the links available in site for next step
    - llm_prompt
        - select next url or check the contents of current page
    - validate:
        - if output = "NAVIGATE_NEXT_URL" => navigate given url
        - if output = "CHECK_CONTENT" => check contents of being in goal
            - yes => pass next node
            - no => process_next_step with urls non-visited
        - if output = "NO_SUITABLE_URL" => error


- get_dom_subsection
    - 

- get_listing
    - 

- navigate_to_next_page


- get_dom_subsection
    - get_all_links_js
    - select with llm => all job links
    - get_dom_structure /w rank
    - select with llm => selector
    - try out to whole html 

# get_all_links_dom

# 


    - execute_js
    - validate (must have)

