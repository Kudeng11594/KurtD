Feature: Sample Viewing
  As a QC manager
  I want to view sample details and inspection data
  So that I can review quality measurements

  Background:
    Given I am logged in as "admin"

  Scenario: View sample list
    When I access the sample list page
    Then I should see all samples

  Scenario: View sample detail
    Given a field sample exists with moisture "14.5"
    When I view the sample detail page
    Then I should see moisture value "14.5"

  Scenario: Search samples by sample number
    Given a field sample exists with moisture "14.5"
    When I search samples by the sample number
    Then I should find the matching sample

  Scenario: View non-existent sample shows 404
    When I view a non-existent sample detail
    Then I should see a 404 page
