# AI-Powered Restaurant Recommendation System (Zomato Use Case)

## Context

This project is an AI-powered restaurant recommendation service inspired by Zomato. It combines a real-world restaurant dataset with a Large Language Model so suggestions reflect both structured filters (location, budget, cuisine, rating) and free-form preferences stated in natural language.

The product is a single application that collects preferences, narrows the dataset to relevant restaurants, asks an LLM to rank and explain those options, and shows a short list the user can act on.

**Repository:** [vibhash0620-cmd/Kickoffproject](https://github.com/vibhash0620-cmd/Kickoffproject)

## Objective

Design and implement an application that:

- Takes user preferences such as location, budget, cuisine, and ratings
- Uses a real-world dataset of restaurants
- Leverages an LLM to generate personalized, human-like recommendations
- Displays clear and useful results to the user

## Data source

Load and preprocess the Zomato restaurant dataset published on Hugging Face:

[ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)

Extract the fields needed for filtering and display, including:

- Restaurant name
- Location
- Cuisine
- Cost
- Rating
- Any other fields required to support additional preferences (for example, service style or suitability for groups)

## User input

Collect the following preferences:

| Preference | Examples |
| --- | --- |
| Location | Bangalore |
| Budget | low, medium, high |
| Cuisine | Italian, Chinese |
| Minimum rating | A numeric threshold the user sets |
| Additional preferences | family-friendly, quick service, or other free-text notes |

Location, budget, cuisine, and minimum rating drive structured filtering. Additional preferences are passed to the LLM so it can reason about fit beyond the structured fields.

## System workflow

### 1. Data ingestion

- Load the Zomato dataset from Hugging Face
- Preprocess records so name, location, cuisine, cost, rating, and related fields are consistent and usable
- Retain enough detail for both filtering and the explanation shown to the user

### 2. User input

- Collect location, budget, cuisine, minimum rating, and any additional preferences
- Treat incomplete or broad preferences as a wider candidate set rather than blocking the request

### 3. Integration layer

- Filter and prepare the restaurant records that match the structured preferences
- Pass those structured results into an LLM prompt
- Design the prompt so the model can compare options, rank them, and justify each choice against the user’s stated preferences

### 4. Recommendation engine

The LLM should:

- Rank the candidate restaurants
- Explain why each recommendation fits the user
- Optionally summarize the set of choices so the user can compare them quickly

### 5. Output display

Present the top recommendations in a clear format. Each result includes:

- Restaurant name
- Cuisine
- Rating
- Estimated cost
- An AI-generated explanation of why it matches

## End-to-end flow

```text
Hugging Face Zomato dataset
        │
        ▼
  Load and preprocess
        │
        ▼
  User preferences ──► Filter candidates
        │                      │
        │                      ▼
        └────────────► LLM prompt (rank + explain)
                               │
                               ▼
                    Top recommendations
                    (name, cuisine, rating,
                     cost, explanation)
```

## Scope

In scope:

- Ingesting and preprocessing the specified Zomato dataset
- Preference collection for location, budget, cuisine, minimum rating, and free-text notes
- Filtering candidates from structured fields before calling the LLM
- Prompting an LLM to rank restaurants and write a short explanation for each
- Showing the top recommendations with name, cuisine, rating, estimated cost, and explanation

The recommendation quality depends on two stages working together: deterministic filtering keeps the candidate set relevant, and the LLM supplies ranking and natural-language justification on top of that set.
