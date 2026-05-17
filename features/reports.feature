Feature: Reports
  As a QC manager
  I want to view generated inspection reports
  So that I can review quality grades and summaries

  Background:
    Given I am logged in as "admin"

  Scenario: View report list
    Given a completed sample exists
    When I access the report list page
    Then I should see at least one report

  Scenario: View report detail
    Given a completed sample exists
    When I view the report detail
    Then I should see the grade information

  Scenario: Filter reports by grade
    Given a completed sample exists
    When I filter reports by grade "A"
    Then I should see matching reports

  Scenario: View non-existent report shows 404
    When I view a non-existent report
    Then I should see a 404 page
