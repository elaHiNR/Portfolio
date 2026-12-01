# Author: Helia Niroomand Rad (helia.n.rad@gmail.com)
package azure.governance.deployment

import future.keywords.in

default allow := false

allowed_regions := {"westeurope", "germanywestcentral"}
allowed_classifications := {"Public", "Internal", "Confidential", "Restricted"}

allow if {
    count(violations) == 0
}

violations contains msg if {
    not input.location in allowed_regions
    msg := sprintf("Disallowed Azure region '%v' for regulated workloads", [input.location])
}

violations contains msg if {
    not input.tags.data_classification in allowed_classifications
    msg := "Missing or invalid 'data_classification' tag"
}

violations contains msg if {
    input.security.encryption_enabled != true
    msg := "Storage/AI resource must have encryption enabled"
}

violations contains msg if {
    input.ai.high_risk == true
    input.ai.human_oversight != true
    msg := "High-risk AI resource requires human oversight enabled"
}
