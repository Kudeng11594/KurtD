Feature: Lab Detection
  As a lab technician
  I want to manage batch samples and record lab measurements
  So that I can perform quality control on rice batches

  Background:
    Given I am logged in as "admin"

  Scenario: Create a new batch
    When I create a batch with number "BATCH-2026-001" and variety "长粒香" and origin "黑龙江"
    Then the batch should appear in the batch list

  Scenario: Add samples to a batch
    Given a batch "BATCH-2026-001" exists
    When I add 2 samples to the batch
    Then the batch should have 2 samples

  Scenario: Enter lab data for a sample
    Given a batch "BATCH-2026-001" exists
    And the batch has at least one sample
    When I enter lab data for the first sample with moisture "13.2" and broken_rice "4.1"
    Then the sample status should be "completed"
    And the sample should have a grade

  Scenario: View batch detail with samples
    Given a batch "BATCH-2026-001" exists
    And the batch has at least one sample
    When I view the batch detail page
    Then I should see the sample list

  Scenario: Submit lab form with invalid data
    Given a batch "BATCH-2026-001" exists
    And the batch has at least one sample
    When I enter lab data with invalid values
    Then I should see validation errors
