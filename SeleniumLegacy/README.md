## Selenium + TestNG Automation Framework

### Target Website
https://the-internet.herokuapp.com/ (Heroku mock website for automation practice)

### Project Structure
```
SeleniumAutomation/
├── pom.xml
├── testng.xml
├── config.properties
├── src/
│   ├── main/java/com/automation/
│   │   ├── base/
│   │   │   └── BaseTest.java
│   │   ├── pages/
│   │   │   ├── HomePage.java
│   │   │   ├── LoginPage.java
│   │   │   ├── CheckboxPage.java
│   │   │   ├── DropdownPage.java
│   │   │   ├── AlertsPage.java
│   │   │   └── DynamicLoadingPage.java
│   │   └── utils/
│   │       └── ConfigReader.java
│   └── test/java/com/automation/tests/
│       ├── LoginTests.java
│       ├── CheckboxTests.java
│       ├── DropdownTests.java
│       ├── AlertsTests.java
│       └── DynamicLoadingTests.java
```

### How to Run

#### From Command Line:
```bash
mvn clean test
```

#### Run specific test class:
```bash
mvn clean test -Dtest=LoginTests
```

### Test Cases
| #  | Test Name                      | Description                                      |
|----|--------------------------------|--------------------------------------------------|
| 1  | testSuccessfulLogin            | Login with valid credentials                     |
| 2  | testFailedLogin                | Login with invalid credentials                   |
| 3  | testCheckboxToggle             | Check and uncheck checkboxes                     |
| 4  | testCheckboxDefaultState       | Verify default checkbox states                   |
| 5  | testDropdownSelection          | Select options from dropdown                     |
| 6  | testDropdownDefaultOption      | Verify default dropdown state                    |
| 7  | testJSAlert                    | Handle JavaScript alert                          |
| 8  | testJSConfirmAccept            | Accept a JS confirm dialog                       |
| 9  | testJSPrompt                   | Enter text in a JS prompt dialog                 |
| 10 | testDynamicLoading             | Wait for dynamically loaded element              |
