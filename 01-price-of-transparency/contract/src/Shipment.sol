// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.30;

/// @notice Research ledger for one shipment. No currency or tokens change hands.
contract Shipment {
    enum Evidence {
        Observed,
        Missing,
        Uncertain,
        ModelOnly
    }
    enum State {
        Pending,
        Review,
        Paid,
        Deducted
    }

    uint256 public constant GROSS = 100_000;
    uint256 public constant DISPUTED = 20_000;
    bytes32 public immutable terms;
    address public immutable assessor;
    address public immutable reviewer;
    uint256 public immutable submitBy;
    uint256 public immutable reviewBy;

    State public state;
    uint256 public credited;
    bytes32 public evidenceDigest;
    bytes32 public rulingDigest;

    event Assessed(bytes32 indexed evidence, Evidence kind, bool breach);
    event Credited(State state, uint256 total);

    constructor(bytes32 agreedTerms, address source, address arbiter, uint256 submissionEnd, uint256 reviewEnd) {
        require(agreedTerms != 0, "missing terms");
        require(source != address(0) && arbiter != address(0) && source != arbiter, "invalid roles");
        require(block.timestamp < submissionEnd && submissionEnd < reviewEnd, "invalid deadlines");
        terms = agreedTerms;
        assessor = source;
        reviewer = arbiter;
        submitBy = submissionEnd;
        reviewBy = reviewEnd;
    }

    function submit(bytes32 agreedTerms, bytes32 digest, Evidence kind, bool breach) external {
        require(msg.sender == assessor, "assessor only");
        require(state == State.Pending && block.timestamp < submitBy, "submission closed");
        require(agreedTerms == terms && digest != 0, "invalid evidence");
        evidenceDigest = digest;
        emit Assessed(digest, kind, breach);
        if (kind != Evidence.Observed) {
            _credit(State.Review);
        } else {
            _credit(breach ? State.Deducted : State.Paid);
        }
    }

    function resolve(bytes32 digest, bool upholdDeduction) external {
        require(msg.sender == reviewer, "reviewer only");
        require(state == State.Review && block.timestamp < reviewBy, "review closed");
        require(digest != 0, "missing ruling");
        rulingDigest = digest;
        _credit(upholdDeduction ? State.Deducted : State.Paid);
    }

    /// @dev Anyone can finalize a lapse. Time alone cannot execute a transaction.
    function expire() external {
        require(
            (state == State.Pending && block.timestamp >= submitBy)
                || (state == State.Review && block.timestamp >= reviewBy),
            "no expired decision"
        );
        _credit(State.Paid);
    }

    function _credit(State next) private {
        state = next;
        credited = next == State.Paid ? GROSS : GROSS - DISPUTED;
        emit Credited(next, credited);
    }
}
