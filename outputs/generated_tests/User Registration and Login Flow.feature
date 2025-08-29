Feature: User Registration and Login Flow
  Test complete user registration and authentication flow

  Background:
    * url 'https://api.example.com'
    * configure connectTimeout = 30000
    * configure readTimeout = 30000
    * def authToken = auth_token
    * header Authorization = 'Bearer ' + authToken
    * def generateTestData = function(dataType, pattern) {
    * if (dataType == 'uuid') {
        * def result = java.util.UUID.randomUUID().toString()
    } else if (dataType == 'timestamp') {
        * def result = java.time.Instant.now().toString()
    } else if (dataType == 'email') {
        * def result = 'test_' + java.util.UUID.randomUUID().toString().substring(0, 8) + '@test.com'
    } else {
        * def result = 'default_value'
    }
    * return result
}
    * def waitForCondition = function(condition, timeout) {
    * def startTime = java.lang.System.currentTimeMillis()
    * def maxWait = timeout
    * def result = false
    * while (!result && (java.lang.System.currentTimeMillis() - startTime) < maxWait) {
        * try {
            * eval result = {{condition}}
        } catch (e) {
            * def sleep = function(millis){ java.lang.Thread.sleep(millis) }
            * call sleep 1000
        }
    }
    * return result
}

    Scenario: User Registration and Login Flow
    Test complete user registration and authentication flow
    
    
    # Step 1: Register New User
    Given path '/users/register'
    And header X-Request-ID = '{{uuid}}'
    And request {"username": "{{random_string}}", "email": "{{email}}", "password": "TestPassword123!", "firstName": "{{random_string}}", "lastName": "{{random_string}}"}
    When method POST
    Then status 201
    And assert responseTime < 5000
    And match response.userId == '#present'
    And match response.username == '#present'
    And match response.email == '#present'
    And match response.createdAt == '#present'
    And match response.userId == '#regex ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    And match response.username == '#notnull'
    And match response.email == '#regex ^[^@]+@[^@]+\.[^@]+$'
    And def new_user_id = response.userId
    And def new_username = response.username
    
    # Step 2: User Login
    Given path '/auth/login'
    And request {"username": "{{new_username}}", "password": "TestPassword123!"}
    When method POST
    Then status 200
    And match response.accessToken == '#present'
    And match response.refreshToken == '#present'
    And match response.expiresIn == '#present'
    And match response.accessToken == '#notnull'
    And match response.expiresIn == ">0"
    And def auth_token = response.accessToken
    And def refresh_token = response.refreshToken
    
    # Step 3: Get User Profile
    Given path '/users/profile'
    And header Authorization = 'Bearer {{auth_token}}'
    When method GET
    Then status 200
    And match response.userId == '#present'
    And match response.username == '#present'
    And match response.email == '#present'
    And match response.firstName == '#present'
    And match response.lastName == '#present'
    And match response.userId == "{{new_user_id}}"
    And match response.username == "{{new_username}}"
    

