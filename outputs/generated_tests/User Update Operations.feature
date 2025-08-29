Feature: User Update Operations
  Test user profile update functionality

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

    Scenario: User Update Operations
    Test user profile update functionality
    
    
    # Step 1: Update User Profile
    Given path '/users/profile'
    And header Authorization = 'Bearer {{auth_token}}'
    And request {"firstName": "UpdatedFirstName", "lastName": "UpdatedLastName", "phone": "+1234567890"}
    When method PUT
    Then status 200
    And match response.userId == '#present'
    And match response.firstName == '#present'
    And match response.lastName == '#present'
    And match response.phone == '#present'
    And match response.updatedAt == '#present'
    And match response.firstName == "UpdatedFirstName"
    And match response.lastName == "UpdatedLastName"
    And match response.phone == "+1234567890"
    
    # Step 2: Verify Profile Update
    Given path '/users/profile'
    And header Authorization = 'Bearer {{auth_token}}'
    When method GET
    Then status 200
    And match response.firstName == "UpdatedFirstName"
    And match response.lastName == "UpdatedLastName"
    And match response.phone == "+1234567890"
    

