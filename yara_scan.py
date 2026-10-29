import yara

# Load the YARA rule file
rules = yara.compile(filepath="rules/malware_rules.yar")

# Scan the test file
matches = rules.match("eicar.com")

# Display the result
if matches:
    print("⚠ Malware Detected!")
    print("Matched Rules:")

    for match in matches:
        print("-", match.rule)

else:
    print("✅ File is Safe.")