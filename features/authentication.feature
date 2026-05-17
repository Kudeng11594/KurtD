Feature: Authentication
  As a QC staff member
  I want to log in and out of the system
  So that I can access quality control functions securely

  Scenario: User logs in with valid credentials
    Given a registered user "admin" with password "admin123"
    When I log in as "admin" with password "admin123"
    Then I should see the dashboard page

  Scenario: User is redirected to login when not authenticated
    When I access the dashboard without logging in
    Then I should be redirected to the login page

  Scenario: User logs out
    Given I am logged in as "admin"
    When I log out
    Then I should be on the login page
