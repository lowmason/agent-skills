'''The 160 queries of plan 118's trigger-eval suite (Task 11), and the probe.

Usage: uv run python queries.py <query-id>   (prints one query's text; run_trigger_reps.sh calls it)

Each of the eight skills in SKILLS has 20 queries: 12 should-load (label `load`, ids <skill>-L01 to -L12) and 8
near misses (label `near-miss`, ids <skill>-N01 to -N08). `target` is the skill the query is scored against.
For a near miss, `sibling` names the skill that should load instead: one of the other seven, or None for a skill
outside the set (the comment beside the query names it). No query text names a skill or quotes a description,
and each text appears once in the suite (test_te_kit.py checks both). split.py assigns each text to train or
validation. The id `probe` prints isolation_probe.txt as it is, so the isolation probe runs as a trigger rep
does. It is not a query id, so triggers.py tally refuses a `probe` folder in a runs root.
'''
import sys
from pathlib import Path
from typing import Literal, NamedTuple

SKILLS = ('explore-data', 'validate-data', 'develop-testing-strategy', 'recommend-probabilistic-model',
          'bayesian-workflow', 'recommend-causal-design', 'track-model-experiments', 'tune-hyperparameters')
LOAD, NEAR_MISS = 'load', 'near-miss'
PROBE = 'probe'
PROBE_FILE = Path(__file__).resolve().parent / 'isolation_probe.txt'


class Query(NamedTuple):
    text: str
    target: str
    label: Literal['load', 'near-miss']
    sibling: str | None


def _skill(target: str, loads: list[str], near_misses: list[tuple[str, str | None]]) -> dict[str, Query]:
    found = {f'{target}-L{n:02d}': Query(text, target, LOAD, None) for n, text in enumerate(loads, 1)}
    found.update({f'{target}-N{n:02d}': Query(text, target, NEAR_MISS, sibling)
                  for n, (text, sibling) in enumerate(near_misses, 1)})
    return found


QUERIES: dict[str, dict[str, Query]] = {
    'explore-data': _skill('explore-data', [
        ('I just got a new parquet drop of store-level sales from a vendor. Before I do anything with it, give me a '
         'first look: row count, column types, nulls per column, and which columns hold a single value.'),
        'We scraped about 40k apartment listings into a CSV last night. Can you profile it in Polars and tell me what looks off?',
        'Is the pair (station_id, obs_date) unique in this weather file, or are there repeated rows? Check it with Polars.',
        ('This raw ingest has values like -1, 9999 and "N/A" scattered through the numeric columns. Which columns use '
         'which placeholder codes? I want to know before I start the analysis.'),
        ('Our revised payroll file should hold one row for each series, month and release date. Before I join it to '
         'anything, confirm that layout and show me how many releases each month has.'),
        'I have an establishment panel by state and quarter. Which states drop in and out over time, and is the panel balanced?',
        ('A data provider sent us microdata on employer payrolls. Start by profiling what we got, then compare its '
         'coverage by industry and state with the published QCEW totals.'),
        ('Load claims_2025.parquet lazily and tell me the cardinality of every string column, plus the top values of '
         'the ones with fewer than 50 levels.'),
        "First time touching this hospital-visits extract. What's in it? I don't know the schema or what half the columns mean.",
        ('Some columns in this CSV came through as strings even though they look numeric. Can you find the mixed-type '
         'columns and show me example bad values?'),
        ('Before I build anything on this survey file, I want a quick profile of it: distributions of the numeric '
         'fields, share missing, and any columns that are nearly all blank.'),
        'How many distinct customers, products and dates are in this transactions table, and are there exact duplicate rows?',
    ], [
        ("I'm about to send this summary table of monthly hires to the policy team. Can you double-check that the "
         'totals reconcile with the source file before it goes out?', 'validate-data'),
        ('Our ingest job sometimes writes a parquet with a missing column and nobody notices. What tests should guard '
         'that job in CI?', 'develop-testing-strategy'),
        ('My outcome is the number of insurance claims per policy and most policies have zero. What kind of model '
         'fits that?', 'recommend-probabilistic-model'),
        ('My NumPyro model of store sales throws hundreds of divergences. How do I diagnose them?', 'bayesian-workflow'),
        ('We opened new branches in some towns in 2021. Did that raise local deposits, and how would I figure that out?',
         'recommend-causal-design'),
        ('I fit six versions of a price model last week and saved nothing about how they differ. How do I keep a '
         'proper record of the runs from here on?', 'track-model-experiments'),
        # recommend-visualization
        ("What's the best chart to show the distribution of home prices across ten cities?", None),
        # bls-data-context
        ('What does the M13 period mean in a BLS time series file?', None),
    ]),
    'validate-data': _skill('validate-data', [
        ('This dashboard number says 1.2 million jobs were added, but the official release says 1.1 million. Before we '
         'publish, figure out where the gap comes from.'),
        ("I'm about to hand off this parquet of cleaned enrollment counts to the reporting team. Give it a last check "
         "for duplicate keys, unexpected nulls and dtype changes compared with last month's file."),
        "I reran yesterday's pipeline and the totals came out different, but no code changed. Can you help me work out why?",
        'Our coverage ratio against the official counts is 99.9% in every state. That seems too good. Can you check it?',
        ('The components of my wage growth breakdown sum to 3.4 but the headline is 3.1. Something is wrong, and this '
         'goes in the memo tomorrow.'),
        "Here's my notebook on regional rent growth. I need a skeptical review of the numbers before I present it Friday.",
        ("The ETL finished green, but I'm worried a cached fallback served old data for a few series. How can I confirm "
         'what actually ran?'),
        'Check that this nowcast table only uses figures that were published by each as-of date, before we circulate it.',
        "My colleague says the merged file is fine. I'd like an independent check before we put our names on it.",
        ('Before the release goes out tomorrow, can you sanity check the state totals in output/final.parquet against '
         'the national figure?'),
        "The share of records with a missing wage jumped from 2% to 15% in this month's output. Is it safe to publish?",
        ('Go over this estimates table one last time: do the percentages add to 100 within each group, and do the row '
         'counts match the input?'),
    ], [
        ('I just downloaded a new file of school enrollment by grade. What columns are in it and what do the values '
         'look like?', 'explore-data'),
        ('We keep shipping parquet files with broken schemas. Which automated checks should I write so the pipeline '
         'fails before it writes one?', 'develop-testing-strategy'),
        ("I've fit five versions of my demand model and can no longer remember which change made the third one better. "
         'How should I keep records from now on?', 'track-model-experiments'),
        ('How do I write up the posterior results of my hierarchical NumPyro model for a room of managers with no '
         'statistics?', 'bayesian-workflow'),
        ('Can a before-and-after comparison of sales tell us whether the price change caused the drop?',
         'recommend-causal-design'),
        ("My gradient boosting model's validation score keeps moving with the learning rate and depth. How should I "
         'search over them?', 'tune-hyperparameters'),
        # systematic-debugging
        ("My Polars join throws a 'column not found' error after I renamed a field. Can you help me fix it?", None),
        # bls-data-context
        ('Why do CES payroll numbers get revised in the February release each year?', None),
    ]),
    'develop-testing-strategy': _skill('develop-testing-strategy', [
        'This scraper package has no tests at all. Where do I start, and what should the first tests cover?',
        ('Our jobs-board scraper silently returned an empty table after the site changed its layout. How do I set up '
         'tests so that gets caught?'),
        ('Should our parser tests hit the live website or use saved HTML pages? We keep getting runs that pass and '
         'fail at random in CI.'),
        ('Our MCMC tests take 20 minutes in CI. How should I split them up with pytest markers so the quick ones run on '
         'every push?'),
        'How do I write a test that my NumPyro model can recover known parameters from simulated data?',
        ('What tests do I need for a Polars pipeline that writes a parquet table every week? I want to catch schema '
         'changes and dropped rows.'),
        ("I'm refactoring our old forecast code and want to be sure the outputs don't change. What's a good way to pin "
         'the current results in tests?'),
        'We only have one smoke test that checks the model runs. What would a proper set of tests for this package look like?',
        'How do I test that my as-of join never pulls in a value revised after the reference date?',
        ('Our sampler gives slightly different numbers on every run. How should tests handle the random seed so they '
         'stay reproducible?'),
        ('Write me a plan for testing an httpx client that downloads files from a government site, without calling the '
         'site in every test run.'),
        'Which assertions should guard the row count, null share and age of the table our ETL produces each night?',
    ], [
        ('Our quarterly report table is ready. Before I send it, can you check that the subtotals add up to the grand '
         'total?', 'validate-data'),
        ('I got a new scrape of job postings. How many rows, what are the columns, and which ones are mostly empty?',
         'explore-data'),
        ('My R-hat values are above 1.05 for two parameters. What should I change in my NumPyro model?',
         'bayesian-workflow'),
        ('How should I set up time-ordered cross-validation folds to pick the regularization strength for my forecast '
         'model?', 'tune-hyperparameters'),
        ('I need a log of every model variant I try for the sales forecast, with its backtest score and what changed.',
         'track-model-experiments'),
        ('Should I use a hidden Markov model or a linear Gaussian state space model for regime changes in monthly '
         'sales?', 'recommend-probabilistic-model'),
        # test-driven-development
        ('Add a function that parses ISO week strings like 2025-W07 into dates. Write its tests before the code.', None),
        # systematic-debugging
        ('One test in our suite fails only when it runs after another test. How do I find out why?', None),
    ]),
    'recommend-probabilistic-model': _skill('recommend-probabilistic-model', [
        ("I'm predicting the number of daily website signups and the variance is much bigger than the mean. What model "
         'family should I start with?'),
        'My data are test scores of students nested in schools nested in districts. What modeling approach makes sense?',
        ("I need to forecast monthly electricity demand with a trend and seasonality, and I'd like uncertainty bands. "
         'Which kind of model fits?'),
        'The outcome is a 1-to-5 satisfaction rating. Should I treat it as continuous or use something else?',
        'I have 300 predictors and only 2,000 rows. What approach would you suggest for predicting churn?',
        ('We measure time until a customer cancels, but many customers are still active. What kind of model handles '
         'that?'),
        ('I want to find groups of similar neighborhoods from about 20 housing indicators. Clustering, a mixture model, '
         'something else?'),
        ('Would a Gaussian process or a simple polynomial fit be better for the relationship between temperature and '
         'energy use?'),
        ('I have dozens of correlated regional price series and want a few common drivers out of them. PCA or a factor '
         'model?'),
        'The outcome is the fraction of each shipment that arrived damaged, between 0 and 1. How should I model it?',
        "Before I fit anything: what's a sensible model for counts of hospital admissions by week and by hospital?",
        'I want to predict the 90th percentile of delivery times, not the mean. What method should I use?',
    ], [
        ("I've written my negative binomial model in NumPyro. How do I choose priors for the dispersion parameter and "
         'check them with prior predictive draws?', 'bayesian-workflow'),
        ('Did the new minimum wage reduce teen employment in the places that raised it? What study design should I use?',
         'recommend-causal-design'),
        ('Before modeling, I want to know how many weeks each hospital reports and whether some hospitals have gaps. '
         'Can you profile the panel?', 'explore-data'),
        ("I've tried Poisson, negative binomial and zero-inflated versions of my model. How do I keep track of which "
         'one is ahead and why?', 'track-model-experiments'),
        ("How many mixture components should my model have? I'd like to pick it with cross-validation without "
         'overfitting.', 'tune-hyperparameters'),
        ("My fitted model's regional predictions don't add up to the national total in the report. Can you check "
         "before it's published?", 'validate-data'),
        # deep-learning
        ('Design a transformer in Flax NNX that predicts the next token for a small text corpus.', None),
        # recommend-visualization
        ('Which plot should I use to compare forecast errors across five models?', None),
    ]),
    'bayesian-workflow': _skill('bayesian-workflow', [
        'Write a NumPyro model for weekly store sales with a store-level random intercept, and fit it with NUTS.',
        'My sampler reports 47 divergent transitions after warmup. What do I do about that?',
        'How do I compare two fitted NumPyro models with LOO and decide whether the difference is meaningful?',
        ('I need help picking priors for a logistic regression of loan default on income and age, then checking them '
         'by simulation.'),
        'The effective sample size for my variance parameter is only 80. Is that a problem, and how do I fix it?',
        ('Turn my posterior draws into a short summary for executives: what the effect probably is and how sure we '
         'are about it.'),
        ('Fit a local level model to monthly unemployment claims in NumPyro and give me the filtered trend with '
         'intervals.'),
        "How do I check whether my model's predictive intervals are calibrated, using PIT values?",
        ('How sensitive are my posterior estimates to the prior on the group-level standard deviation? Show me how to '
         'check.'),
        'Convert my NumPyro MCMC output to an ArviZ object and plot the trace and the 94% HDI for each parameter.',
        ('My multilevel model of crime rates pulls the small towns a long way toward the overall mean. Is that '
         'expected, and how do I explain it?'),
        ('Build a Poisson regression with an offset for exposure in NumPyro, sample it, and report the posterior for '
         'the rate ratio.'),
    ], [
        ('Which model should I use for daily counts of bike rentals that depend on the weather?',
         'recommend-probabilistic-model'),
        ('I have eight model variants with their ELPD values in a spreadsheet. Help me set up a proper log so I can '
         'tell which won and why.', 'track-model-experiments'),
        ('Should I raise target_accept to 0.95 or increase max_tree_depth? I want a systematic way to choose these '
         'sampler settings.', 'tune-hyperparameters'),
        ('How should I test our NumPyro model code in CI without running a full MCMC chain each time?',
         'develop-testing-strategy'),
        ('We want to know whether a tutoring program raised test scores. Students chose to join. What design could '
         'identify the effect?', 'recommend-causal-design'),
        ('Before I build a model of hospital stays, can you profile the admissions file: null counts, odd codes, '
         'duplicate records?', 'explore-data'),
        # deep-learning
        ('Train a small convolutional network in JAX to classify satellite image tiles.', None),
        # recommend-visualization
        ('Make an Altair chart of monthly sales by region with one small panel per region.', None),
    ]),
    'recommend-causal-design': _skill('recommend-causal-design', [
        ("Several states raised their minimum wage in 2023 and others didn't. How should I estimate the effect on "
         'restaurant jobs?'),
        ('Our app rolled out a new onboarding flow to half the users at random. How do I analyze whether it improved '
         'retention?'),
        ('Students just above a test-score cutoff get a scholarship. Can I use that to learn whether the scholarship '
         'raises graduation?'),
        "Did the city's congestion charge actually cut traffic, or were trips already falling? What approach would answer that?",
        "Customers who used the loyalty card spent more. Is that the card's effect, or are those just different customers?",
        'Only one region adopted the new tax policy. Is there a way to build a comparison region from the others?',
        ("I'd like to draw a diagram of what affects both job training take-up and earnings, so I know what to adjust "
         'for.'),
        ('Distance to the nearest clinic affects whether people get screened. Could I use it as an instrument for the '
         'effect of screening on outcomes?'),
        ('A new safety rule started in March 2022. With monthly accident data from 2018 on, how should I test whether '
         'it worked?'),
        ("Patients' treatment changes over time depending on how they respond. How do I estimate the effect of "
         'staying on the drug?'),
        ('Can observational data on remote workers tell us whether remote work lowers productivity, or is that question '
         'hopeless here?'),
        "Should I use matching or weighting to compare firms that took the subsidy with firms that didn't?",
    ], [
        ('What model should I use to predict which customers will cancel next month? I just need good predictions.',
         'recommend-probabilistic-model'),
        ("I've set up a varying-intercepts model by state in NumPyro. Fit it and check the convergence diagnostics.",
         'bayesian-workflow'),
        ('Before the policy study, show me which states are in the panel each year and how many firms each has.',
         'explore-data'),
        ('My effect estimate table is going in a report tomorrow. Check that the numbers match the regression output '
         'and the counts match the data.', 'validate-data'),
        ("I've run six versions of my sales forecast with different features. Which one should we ship, and how do I "
         'document why?', 'track-model-experiments'),
        ('How do I choose the penalty strength for a lasso regression with grouped data so I do not leak across '
         'groups?', 'tune-hyperparameters'),
        ('What tests should our package have for the function that estimates treatment effects, so a refactor cannot '
         'silently change the numbers?', 'develop-testing-strategy'),
        # recommend-visualization
        ('Plot the monthly accident counts before and after March 2022 with a clear marker for the change.', None),
    ]),
    'track-model-experiments': _skill('track-model-experiments', [
        ("I've now fit about ten versions of my demand model with different priors, and I've lost track of what each "
         'one changed. Help me get organized.'),
        ('Set up a simple log for my forecasting runs: what changed, the backtest score, and a note on why I kept or '
         'dropped it.'),
        'I compared four model variants by LOO. Which one should we put into production, and how do I record the decision?',
        'How do I know when to stop trying new versions of this model? Each tweak gains less and less.',
        ('My new forecast models all beat each other by tiny margins. Should they also be compared against a seasonal '
         'naive forecast?'),
        ('I want to rank my gradient boosting variants by their five-fold CV scores, all with the same folds, and keep '
         'a record of each.'),
        ("Last month a model version scored better and I can't reproduce what was different about it. How should I "
         "track runs so this doesn't happen again?"),
        'Compare these three forecasting variants with leave-future-out validation and tell me which to keep.',
        'I keep a folder per model variant with plots and fit objects. What should a summary across those folders look like?',
        ('Two of my model versions differ in both the likelihood and the predictors. How should I record that so a '
         'later reader knows what drove the gain?'),
        ("We're choosing between five candidate churn models scored on the same holdout. Write up a comparison table "
         'and a recommendation.'),
        ("Every week I try a new idea for the inflation nowcast. I'd like one place that lists each attempt and its "
         'score against the baseline.'),
    ], [
        ('Search the learning rate and number of trees for my boosting model with Optuna, using 5-fold CV.',
         'tune-hyperparameters'),
        ('How do I compute and interpret the ELPD difference and its standard error between my two NumPyro models?',
         'bayesian-workflow'),
        ('For counts of complaints per branch, should I start with a Poisson or a negative binomial model?',
         'recommend-probabilistic-model'),
        ("The winning model's forecasts go to the board on Monday. Check the published table against the model output "
         'before it goes out.', 'validate-data'),
        ("How do I write regression tests that fail if a refactor changes my model's fitted coefficients?",
         'develop-testing-strategy'),
        ("I've got a new panel of weekly prices from a vendor. Profile it before I start building any forecasting "
         'models.', 'explore-data'),
        # evaluate-deep-learning
        ('I trained three neural network checkpoints with different seeds. How should I compare them fairly?', None),
        # design-architecture
        ('Should our team standardize on DuckDB or Polars for the forecasting pipeline? I want the decision written '
         'down with its trade-offs.', None),
    ]),
    'tune-hyperparameters': _skill('tune-hyperparameters', [
        'Pick the regularization strength for my logistic regression without leaking information. What CV setup should I use?',
        'My random forest overfits. Help me search over max depth and minimum leaf size in a sensible way.',
        ("I'm forecasting weekly demand. How should I set up cross-validation folds so the hyperparameter search "
         "doesn't peek at the future?"),
        ('Run an Optuna study over the learning rate, batch size and dropout for my small neural network, with early '
         'stopping.'),
        "How many hidden states should my HMM have? I'd like a principled way to pick it.",
        ('My data have repeated measurements per patient. Which cross-validation splitter should I use when choosing '
         'model settings?'),
        'What AR order should my time series model use, and how do I choose it without overfitting the history?',
        'Is it even worth searching hyperparameters for this model with only 400 rows, or should I keep the defaults?',
        'How many spline knots should I use in my GAM for temperature, and how do I pick that number?',
        ('I have a budget of about 50 trials for an expensive model. What search strategy gets the most out of them, '
         'and should I stop bad trials early?'),
        'The SVI fit of my NumPyro model is unstable. How do I choose the learning rate and the number of steps?',
        ('After the search, how do I pass the best configuration on so it gets compared fairly with my other model '
         'versions?'),
    ], [
        ("I've got three finished model variants with backtest scores. Help me record them and decide which to ship.",
         'track-model-experiments'),
        ('How do I test that our pipeline never uses a data vintage published after the as-of date?',
         'develop-testing-strategy'),
        ("My NUTS chains disagree with each other and R-hat is 1.3. What's wrong with my model?", 'bayesian-workflow'),
        ("I'm modeling counts of website errors per hour. Which model family should I start with?",
         'recommend-probabilistic-model'),
        ('Before tuning anything, I want to know what is in this feature table: types, null shares, and which columns '
         'are constant.', 'explore-data'),
        ("The model scores in my slide deck don't match what I got when I reran the notebook. Which is right before I "
         'present it?', 'validate-data'),
        # optimize-jax
        ('My JAX training step recompiles on every call. How do I stop that?', None),
        # deep-learning
        ("My transformer's loss spikes and then goes to NaN partway through training. What's going on?", None),
    ]),
}
QUERY_IDS: dict[str, Query] = {qid: query for by_id in QUERIES.values() for qid, query in by_id.items()}


def main() -> None:
    if len(sys.argv) != 2 or (sys.argv[1] not in QUERY_IDS and sys.argv[1] != PROBE):
        raise SystemExit(f'usage: queries.py <query-id>|{PROBE}   (ids: <skill>-L01..L12, <skill>-N01..N08)')
    if sys.argv[1] == PROBE:
        sys.stdout.write(PROBE_FILE.read_text())
        return
    print(QUERY_IDS[sys.argv[1]].text)


if __name__ == '__main__':
    main()
