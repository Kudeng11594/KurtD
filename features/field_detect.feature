Feature: Field Detection
  As a field inspector
  I want to submit field sample inspection data
  So that I can record quality measurements from收购站点

  Background:
    Given I am logged in as "admin"

  Scenario: Submit valid field sample
    When I submit a field sample at site "收购站A" with moisture "14.5" and broken_rice "3.2"
    Then I should see the inspection result
    And the result should show moisture value "14.5"
    And the result should show broken_rice value "3.2"

  Scenario: Submit field sample with missing data shows errors
    When I submit a field sample with empty data
    Then I should see validation errors on the form

  Scenario: View field result for a non-existent sample
    When I access a non-existent field result
    Then I should see a 404 page
